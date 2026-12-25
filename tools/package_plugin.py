"""Check a single-service source directory and build a portable OpenAI review ZIP.

This repository profile uses shared skills, PNG icons and OAuth with DCR.
Run from the repository root. This command never connects to a server.
"""
import argparse
import io
import json
import re
import struct
import sys
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

import yaml

SCHEMA = "https://agent-plugins.org/schemas/1.0.0/"
OA = "com.openai"
PROFILE = Path(__file__).resolve().parents[1] / "publishing/openai/mcp.json"
LINKS = {"websiteURL": "homepage", "privacyPolicyURL": "privacyPolicyUrl",
         "termsOfServiceURL": "termsOfServiceUrl", "supportURL": "supportUrl"}
ATTRIBUTION = {"X-Patsnap-Plugin-Id": "name", "X-Patsnap-Plugin-Version": "version"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items):
    result = {}
    for key, val in items:
        require(key not in result, f"Duplicate JSON key {key}")
        result[key] = val
    return result


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except ValueError as exc:
        raise ValueError(f"{path} — {exc}") from exc


def data(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def line(value, limit, key):
    require(isinstance(value, str) and value.strip() and len(value) <= limit
            and len(value.splitlines(keepends=True)) == 1 and value == value.strip()
            and not re.search(r"[\x00-\x1f\x7f]", value), f"{key} needs 1–{limit} characters on one line")


def https(value, key):
    line(value, 1024, key)
    url = urlsplit(value)
    require(url.scheme == "https" and url.hostname and url.username is None
            and not any(c.isspace() for c in value), f"{key} must be an HTTPS URL without credentials")


def icon(folder, ref):
    require(isinstance(ref, str) and ref.startswith("./") and ".." not in ref.split("/")
            and "\\" not in ref and ref.endswith(".png"), f"Unsafe PNG path {ref}")
    require(not {"__pycache__", "evals"} & set(Path(ref).parts), f"Icon is outside release files: {ref}")
    path = folder / ref
    require(path.is_file() and path.relative_to(folder).as_posix() == ref[2:], f"Check {ref}")
    current = folder
    for part in Path(ref).parts:
        require(part in {child.name for child in current.iterdir()}, f"Check case of {ref}")
        current = current / part
    raw = path.read_bytes()
    require(32 <= len(raw) <= 5 * 1024**2 and raw.startswith(b"\x89PNG\r\n\x1a\n")
            and raw[12:16] == b"IHDR" and b"IEND" in raw[-12:], f"Invalid PNG or size at {ref}")
    width, height = struct.unpack(">II", raw[16:24])
    require(48 <= width == height <= 4096, f"Expected a square 48–4096 pixel PNG at {ref}")


def check_listing(plugin, root, claude):
    ui = root["extensions"][OA]["interface"]
    require(isinstance(ui, dict), "Missing OpenAI interface")
    for key, limit in (("displayName", 30), ("shortDescription", 30), ("developerName", 80)):
        line(ui[key], limit, key)
    require(not re.search(r"\b(?:plugin|MCP(?: server)?)$", ui["displayName"], re.I),
            "Use a product name without a Plugin or MCP suffix")
    require(ui["category"].strip(), "Choose an OpenAI category")
    require(ui["longDescription"].strip() and len(ui["longDescription"]) <= 4000, "Check longDescription")
    tags = root.get("keywords", [])
    require(isinstance(tags, list) and len(tags) <= 25 and all(isinstance(t, str) and t.strip() for t in tags),
            "keywords must be an array of at most 25 nonblank strings")
    prompts = ui.get("defaultPrompt", [])
    if isinstance(prompts, str):
        prompts = [prompts]
    require(isinstance(prompts, list) and len(prompts) <= 3, "Use at most three default prompts")
    seen = set()
    for prompt in prompts:
        line(prompt, 128, "defaultPrompt")
        normalized = " ".join(prompt.lower().split())
        require(normalized not in seen and "@" not in prompt, "Use unique prompts without mentions")
        seen.add(normalized)
    require(isinstance(ui["capabilities"], list) and len(ui["capabilities"]) <= 20, "Check capabilities")
    for cap in ui["capabilities"]:
        line(cap, 120, "capabilities")
    for key, other in LINKS.items():
        https(ui[key], key)
        require(ui[key] == claude[other], f"Compare {key} with Claude {other}")
    https(claude["documentationUrl"], "documentationUrl")
    for key in ("logo", "composerIcon", "logoDark", "composerIconDark"):
        if key in ui or key in ("logo", "composerIcon"):
            require(ui[key].startswith("./assets/"), f"Store {key} under ./assets/")
            icon(plugin, ui[key])
    icon(plugin, claude["icon"])


def check_review(review):
    # This single-MCP profile targets initial review. Draft uploads may be partial.
    require(isinstance(review, dict) and set(review) == {"test_cases"},
            "This template allows only review.test_cases. Keep reviewer access details in the dashboard.")
    groups = review["test_cases"]
    require(isinstance(groups, dict) and set(groups) == {"positive", "negative"},
            "Expected review.test_cases with positive and negative lists")
    common = ("description", "prompt")
    extra = ("tools_triggered", "expected_behavior")
    allowed = {*common, *extra, "file_attachment_urls", "expected_output_url"}
    for group, size in (("positive", 5), ("negative", 3)):
        items = groups[group]
        require(isinstance(items, list) and len(items) == size,
                f"Initial MCP review requires exactly {size} {group} cases")
        for index, item in enumerate(items):
            path = f"review.test_cases.{group}[{index}]"
            require(isinstance(item, dict) and set(item) <= allowed, f"Check fields at {path}")
            for key in common + extra:
                if group == "negative" and key in extra and key not in item:
                    continue
                value = item.get(key)
                require(isinstance(value, str) and value.strip(), f"Expected text at {path}.{key}")
            if group == "positive":
                require(len(item["description"]) <= 4000, f"{path}.description exceeds 4000 characters")
            attachments = item.get("file_attachment_urls", [])
            require(isinstance(attachments, list), f"Expected a list at {path}.file_attachment_urls")
            for url in attachments:
                https(url, f"{path}.file_attachment_urls")
            if "expected_output_url" in item:
                https(item["expected_output_url"], f"{path}.expected_output_url")


def public_mcp(plugin, root, profile):
    portable = load(plugin / "mcp.json")
    require(portable["$schema"] == SCHEMA + "mcp.schema.json", "Check mcp.json schema")
    servers = portable["mcpServers"]
    compat = load(plugin / ".mcp.json")["mcpServers"]
    require(len(servers) == 1 and servers.keys() == compat.keys(), "Expected one shared MCP key")
    key, entry = next(iter(servers.items()))
    other = compat[key]
    require(entry["type"] == "streamable-http" and other["type"] == "http", "Check MCP transports")
    require(entry["url"] == other["url"], "MCP URLs differ")
    https(entry["url"], "MCP endpoint")
    for config in (entry, other):
        for header, value in config.get("headers", {}).items():
            require(header in ATTRIBUTION and value == root[ATTRIBUTION[header]],
                    "Unexpected header or stale attribution. Check the source before distribution.")
    require(set(entry) <= {"type", "url", "headers"}, "Keep OpenAI extensions in the release profile")
    public = load(profile)
    require(public["$schema"] == portable["$schema"] and public["mcpServers"].keys() == servers.keys(),
            "Check the schema and server key in the OpenAI profile")
    service = public["mcpServers"][key]
    require(service["type"] == entry["type"] and service["url"] == entry["url"], "Check OpenAI endpoint")
    require(set(service) == {"type", "url", "extensions"} and set(service["extensions"]) == {OA}
            and set(service["extensions"][OA]) == {"auth"}, "Check public MCP fields and remove headers")
    auth = service["extensions"][OA]["auth"]
    require(auth["type"] == "oauth" and auth["client"] == {"mode": "dcr"},
            "This profile expects OAuth with dynamic client registration")
    urls = ("authorizationUrl", "tokenUrl", "registrationUrl")
    require(set(auth) == {"type", "client", *urls}, "Check public OAuth fields. Keep secrets out of JSON.")
    for name in urls:
        https(auth[name], name)
    # Rebuild from selected fields. Never send compatibility headers or setup text.
    return {"$schema": portable["$schema"], "mcpServers": {key: service}}


def check_skills(plugin, name):
    skills = sorted((plugin / "skills").glob("*/SKILL.md"))
    require(skills, "No skills found")
    require(len({s.parent.name.lower() for s in skills}) == len(skills), "Duplicate skill names")
    for file in skills:
        slug = file.parent.name
        require(re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", slug) and len(f"{name}:{slug}") <= 64,
                f"Invalid or long skill identity {name}:{slug}")
        text = file.read_text(encoding="utf-8")
        meta = re.match(r"^---\n(.*?)\n---\n(.+)$", text, re.S)
        require(meta and meta[2].strip(), f"Missing frontmatter or body in {file}")
        header = yaml.safe_load(meta[1])
        require(header["name"] == slug and header["description"].strip()
                and len(header["description"]) <= 1024, f"Check name or description in {file}")
        agent = file.parent / "agents/openai.yaml"
        ui = yaml.safe_load(agent.read_text(encoding="utf-8"))["interface"]
        require(ui["display_name"].strip() and ui["short_description"].strip(), f"Check {agent}")
        for key in ("icon_small", "icon_large"):
            if key in ui:
                icon(file.parent, ui[key])
    return len(skills)


def build(plugin, package_name=None, version=None, profile=PROFILE):
    require(plugin.is_dir() and not plugin.is_symlink(), "Choose a real plugin folder")
    names = set()
    for path in plugin.rglob("*"):
        require(not path.is_symlink(), f"Symlink not allowed in {path}")
        key = path.relative_to(plugin).as_posix().casefold()
        require(key not in names and "\\" not in key and ":" not in key, f"Unsafe or duplicate path {path}")
        names.add(key)
    root = load(plugin / "plugin.json")
    require(root["$schema"] == SCHEMA + "plugin.schema.json", "Check plugin.json schema")
    claude = load(plugin / ".claude-plugin/plugin.json")
    codex = load(plugin / ".codex-plugin/plugin.json")
    for key in ("name", "version", "description", "author"):
        require(root[key] == claude[key] == codex[key], f"Synchronize {key} across manifests")
    for config in (claude, codex):
        require(config["mcpServers"] == "./.mcp.json" and config["skills"] == "./skills/",
                "Check relative skills and MCP paths")
    check_listing(plugin, root, claude)
    require(claude["license"] == root["license"] and root["license"].strip(), "Check license")
    require(claude["homepage"] == root["homepage"], "Align homepage with Claude")
    require(claude["repository"] == root["repository"], "Align repository with Claude")
    ui = root["extensions"][OA]["interface"]
    require(ui == codex["interface"], "Codex interface differs from portable OpenAI metadata")
    mcp = public_mcp(plugin, root, profile)
    readme = (plugin / "README.md").read_text(encoding="utf-8")
    prose = re.sub(r"(?ms)^```.*?^```[^\n]*", "", readme)
    require(len(re.findall(r"[A-Za-z]+", prose)) >= 40, "Add at least 40 words of README prose")
    require(claude["privacyPolicyUrl"] in readme, "Link the privacy policy in the plugin guide")
    require((plugin / "LICENSE").read_bytes().strip(), "Bundle a license")
    require((package_name is None) == (version is None), "Supply both package name and version for an update")
    if package_name is not None:
        root.update(name=package_name, version=version)
    name, ver = root["name"], root["version"]
    require(len(name) <= 64 and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), "Check package name")
    require(len(ver) <= 64 and re.fullmatch(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}", ver),
            "This template uses numeric major.minor.patch versions")
    count = check_skills(plugin, name)
    settings = root["extensions"][OA]
    require(set(settings) <= {"interface", "review"},
            "Check additional OpenAI settings before expanding this profile")
    # An existing listing keeps its own cases when review is omitted.
    root["extensions"] = {OA: {"interface": ui}}
    if package_name is None:
        check_review(settings.get("review"))
        root["extensions"][OA]["review"] = settings["review"]
    files = {"plugin.json": data(root), "mcp.json": data(mcp)}
    icons = {ui[k][2:] for k in ("logo", "composerIcon", "logoDark", "composerIconDark") if k in ui}
    for path in sorted(plugin.rglob("*")):
        rel = path.relative_to(plugin)
        if not path.is_file():
            continue
        if rel.as_posix() not in icons | {"README.md", "LICENSE"}:
            if rel.parts[0] != "skills":
                continue
            if {"__pycache__", "evals"} & set(rel.parts) or path.name == ".DS_Store" or path.suffix == ".pyc":
                continue
            require(len(rel.parts) >= 3 and (plugin / "skills" / rel.parts[1] / "SKILL.md").is_file()
                    and not any(k.startswith(".") for k in rel.parts)
                    and path.suffix.lower() in {".json", ".md", ".yaml", ".html", ".py", ".mjs", ".png"},
                    f"Review unexpected skill file before adding it to the package profile: {rel}")
        files[rel.as_posix()] = path.read_bytes()
    require(icons <= files.keys(), "Check exact icon paths and capitalization")
    require(len(files) <= 5000 and sum(map(len, files.values())) <= 512 * 1024**2, "Package too large")
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for key, content in sorted(files.items()):
            require(len(PurePosixPath(key).parts) <= 20 and len(content) <= 100 * 1024**2, f"Check {key}")
            info = zipfile.ZipInfo(key)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED)
    require(stream.tell() <= 100 * 1024**2, "Compressed ZIP too large")
    return f"{name}-{ver}-openai.zip", stream.getvalue(), count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plugin", type=Path, default=Path("plugins/patsnap-ip"))
    parser.add_argument("--profile", type=Path, default=PROFILE, help="OpenAI MCP configuration")
    parser.add_argument("--output", type=Path, help="Output directory outside the plugin. Omit for checks only.")
    parser.add_argument("--package-name", help="Existing OpenAI listing ID. Use with --version to omit review cases.")
    parser.add_argument("--version", help="Numeric version for the existing listing")
    args = parser.parse_args()
    try:
        filename, payload, count = build(args.plugin, args.package_name, args.version, args.profile)
        if args.output:
            require(args.plugin.resolve() not in (args.output.resolve(), *args.output.resolve().parents),
                    "Keep build output outside the plugin")
            args.output.mkdir(exist_ok=True, parents=True)
            target = args.output / filename
            require(not target.is_symlink(), "Refusing to write to a symlink")
            target.write_bytes(payload)
            print(target)
        review_status = ("5 positive and 3 negative review cases included" if args.package_name is None
                         else "Review cases omitted for the existing listing")
        print(f"Local checks passed for {count} skills. {review_status}. No upload or service call was made.")
    except (KeyError, TypeError, AttributeError, OSError, ValueError, yaml.YAMLError) as exc:
        sys.exit(f"Check failed — {exc}")
