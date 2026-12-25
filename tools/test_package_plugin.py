"""Offline packaging tests using temporary copies of the IP plugin."""
from package_plugin import PROFILE, build

import io
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "plugins/patsnap-ip"


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.plugin = shutil.copytree(SOURCE, Path(temp.name) / "plugin", symlinks=True)

    def read(self, name):
        return json.loads((self.plugin / name).read_text(encoding="utf-8"))

    def write(self, name, obj):
        (self.plugin / name).write_text(json.dumps(obj), encoding="utf-8")

    def test_portable_zip(self):
        result = build(self.plugin)
        self.assertEqual(result, build(self.plugin))
        filename, payload, count = result
        self.assertTrue(filename.endswith("-openai.zip"))
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            names = archive.namelist()
            self.assertEqual({p.split("/")[0] for p in names},
                             {"plugin.json", "mcp.json", "README.md", "LICENSE", "skills", "assets"})
            self.assertNotIn("evals", {part for p in names for part in p.split("/")})
            self.assertEqual(count, sum(p.endswith("/SKILL.md") for p in names))
            self.assertEqual(count, len(list(self.plugin.glob("skills/*/SKILL.md"))))
            ui = json.loads(archive.read("plugin.json"))["extensions"]["com.openai"]["interface"]
            self.assertIn(ui["logo"][2:], names)
            server = json.loads(archive.read("mcp.json"))["mcpServers"]["patsnap-ip"]
            self.assertNotIn("headers", server)
            self.assertEqual(server["extensions"]["com.openai"]["auth"]["type"], "oauth")

    def test_claude_directory_icon_matches_the_openai_logo(self):
        ref = self.read(".claude-plugin/plugin.json")["icon"]
        self.assertEqual(ref, "./.claude-plugin/icon.png")
        _, payload, _ = build(self.plugin)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            ui = json.loads(archive.read("plugin.json"))["extensions"]["com.openai"]["interface"]
            self.assertEqual(ui["logo"], "./assets/logo.png")
            self.assertEqual((self.plugin / ref).read_bytes(), archive.read(ui["logo"][2:]))
            self.assertNotIn(ref[2:], archive.namelist())

    def test_missing_claude_directory_icon(self):
        (self.plugin / ".claude-plugin/icon.png").unlink(missing_ok=True)
        with self.assertRaisesRegex(ValueError, r"\.claude-plugin/icon\.png"):
            build(self.plugin)

    def test_listing_override_only_affects_the_archive(self):
        original = self.read("plugin.json")
        with self.assertRaisesRegex(ValueError, "version"):
            build(self.plugin, package_name="app-example")
        name, payload, _ = build(self.plugin, package_name="app-example", version="2.0.0")
        self.assertEqual(name, "app-example-2.0.0-openai.zip")
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            manifest = json.loads(archive.read("plugin.json"))
            self.assertEqual((manifest["name"], manifest["version"]), ("app-example", "2.0.0"))
            self.assertNotIn("review", manifest["extensions"]["com.openai"])
            self.assertEqual(json.loads(archive.read("mcp.json")), json.loads(PROFILE.read_text()))
        self.assertEqual(self.read("plugin.json"), original)

    def test_first_review_cases_match_the_manifest_and_reference(self):
        example = REPO / "docs/publishing/openai-review.example.json"
        expected = json.loads(example.read_text(encoding="utf-8"))["review"]
        _, payload, _ = build(self.plugin)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            root = json.loads(archive.read("plugin.json"))
            self.assertEqual(root, self.read("plugin.json"))
            self.assertEqual(json.loads(archive.read("mcp.json")), json.loads(PROFILE.read_text()))
            review = root["extensions"]["com.openai"]["review"]
            self.assertEqual(review, expected)
            self.assertEqual(len(review["test_cases"]["positive"]), 5)
            self.assertEqual(len(review["test_cases"]["negative"]), 3)

    def test_first_review_requires_both_complete_lists(self):
        root = self.read("plugin.json")
        settings = root["extensions"]["com.openai"]
        review = settings.pop("review")
        self.write("plugin.json", root)
        with self.assertRaisesRegex(ValueError, "review"):
            build(self.plugin)
        settings["review"] = review
        cases = review["test_cases"]
        for group in ("positive", "negative"):
            items = cases[group]
            for invalid in (items[:-1], items + items[:1], None, "x" * len(items)):
                with self.subTest(group=group, value=type(invalid)):
                    cases[group] = invalid
                    self.write("plugin.json", root)
                    with self.assertRaisesRegex(ValueError, group):
                        build(self.plugin)
            cases[group] = items

    def test_required_review_fields_must_be_nonblank_strings(self):
        for group, key, value in (
            ("positive", "tools_triggered", ["search_patent"]),
            ("positive", "expected_behavior", "   "),
            ("positive", "description", "x" * 4001),
            ("negative", "description", None),
            ("negative", "prompt", ""),
        ):
            with self.subTest(group=group, key=key):
                root = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
                item = root["extensions"]["com.openai"]["review"]["test_cases"][group][0]
                if value is None:
                    del item[key]
                else:
                    item[key] = value
                self.write("plugin.json", root)
                with self.assertRaisesRegex(ValueError, key):
                    build(self.plugin)

    def test_review_rejects_private_or_unexpected_keys(self):
        for path, key in (((), "test_credentials"), ((), "reviewer_instructions"),
                          (("test_cases",), "other"), (("test_cases", "positive", 0), "token")):
            with self.subTest(key=key):
                root = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
                field = root["extensions"]["com.openai"]["review"]
                for part in path:
                    field = field[part]
                field[key] = "placeholder"
                self.write("plugin.json", root)
                with self.assertRaisesRegex(ValueError, "review"):
                    build(self.plugin)

    def test_custom_case_and_optional_urls_survive_packaging(self):
        root = self.read("plugin.json")
        item = root["extensions"]["com.openai"]["review"]["test_cases"]["positive"][0]
        item.update(prompt="Custom review prompt", file_attachment_urls=["https://example.org/input.pdf"],
                    expected_output_url="https://example.org/output.pdf")
        self.write("plugin.json", root)
        _, payload, _ = build(self.plugin)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            self.assertEqual(json.loads(archive.read("plugin.json")), root)
        item["file_attachment_urls"] = "https://example.org/input.pdf"
        self.write("plugin.json", root)
        with self.assertRaisesRegex(ValueError, "file_attachment_urls"):
            build(self.plugin)

    def test_keyword_limit_counts_phrases(self):
        for count in (25, 26):
            for name in ("plugin.json", ".claude-plugin/plugin.json"):
                obj = self.read(name)
                obj["keywords"] = [f"patent search {i}" for i in range(count)]
                self.write(name, obj)
            if count == 25:
                build(self.plugin)
            else:
                with self.assertRaisesRegex(ValueError, "keywords"):
                    build(self.plugin)

    def test_missing_logo_file_and_path_traversal(self):
        for ref in ("./assets/missing.png", "./assets/../assets/logo.png"):
            with self.subTest(ref=ref):
                for name in ("plugin.json", ".codex-plugin/plugin.json"):
                    obj = self.read(name)
                    settings = obj["extensions"]["com.openai"] if name == "plugin.json" else obj
                    settings["interface"]["logo"] = ref
                    self.write(name, obj)
                with self.assertRaisesRegex(ValueError, "png"):
                    build(self.plugin)

    def test_codex_logo_does_not_fill_a_missing_portable_logo(self):
        obj = self.read("plugin.json")
        del obj["extensions"]["com.openai"]["interface"]["logo"]
        self.write("plugin.json", obj)
        with self.assertRaisesRegex((ValueError, KeyError), "logo"):
            build(self.plugin)

    def test_public_mcp_profile(self):
        for change in ("auth", "headers", "url", "registrationUrl"):
            with self.subTest(change=change):
                obj = json.loads(PROFILE.read_text(encoding="utf-8"))
                server = obj["mcpServers"]["patsnap-ip"]
                auth = server["extensions"]["com.openai"]
                if change == "auth":
                    del auth["auth"]
                elif change == "headers":
                    server["headers"] = {"X-Example": "sample"}
                elif change == "url":
                    server["url"] = "https://example.org/mcp"
                else:
                    del auth["auth"]["registrationUrl"]
                profile = self.plugin.parent / "mcp.json"
                profile.write_text(json.dumps(obj), encoding="utf-8")
                with self.assertRaises((ValueError, KeyError)):
                    build(self.plugin, profile=profile)

    def test_long_upgrade_identity(self):
        with self.assertRaisesRegex(ValueError, "skill identity"):
            build(self.plugin, "app-" + "a" * 32, "2.0.0")

    def test_missing_plugin_readme(self):
        (self.plugin / "README.md").unlink()
        with self.assertRaisesRegex((FileNotFoundError, ValueError), "README"):
            build(self.plugin)

    def set_skill_icon(self, path):
        file = self.plugin / "skills/ip-novelty-search/agents/openai.yaml"
        obj = yaml.safe_load(file.read_text(encoding="utf-8"))
        obj["interface"]["icon_small"] = path
        file.write_text(yaml.safe_dump(obj), encoding="utf-8")

    def test_missing_skill_icon(self):
        self.set_skill_icon("./assets/missing.png")
        with self.assertRaisesRegex(ValueError, "missing.png"):
            build(self.plugin)

    def test_skill_icon_cannot_depend_on_excluded_evals(self):
        folder = self.plugin / "skills/ip-novelty-search/evals"
        folder.mkdir(exist_ok=True)
        shutil.copyfile(self.plugin / "assets/logo.png", folder / "sample.png")
        self.set_skill_icon("./evals/sample.png")
        with self.assertRaises(ValueError):
            build(self.plugin)

    def test_reused_skill_name(self):
        skills = self.plugin / "skills"
        shutil.copytree(skills / "ip-novelty-search", skills / "duplicate")
        with self.assertRaisesRegex(ValueError, "name"):
            build(self.plugin)

    def test_duplicate_json_key(self):
        file = self.plugin / "plugin.json"
        text = file.read_text(encoding="utf-8")
        file.write_text(text.replace("{", '{"name":"duplicate",', 1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            build(self.plugin)

    def test_stale_codex_interface(self):
        name = ".codex-plugin/plugin.json"
        obj = self.read(name)
        obj["interface"]["shortDescription"] = "Stale copy"
        self.write(name, obj)
        with self.assertRaisesRegex(ValueError, "interface"):
            build(self.plugin)

    def test_symlink_outside_plugin(self):
        outside = self.plugin.parent / "outside.md"
        outside.write_text("Outside the package", encoding="utf-8")
        (self.plugin / "skills/ip-novelty-search/linked.md").symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            build(self.plugin)


if __name__ == "__main__":
    unittest.main()
