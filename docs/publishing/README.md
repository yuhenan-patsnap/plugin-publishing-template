# Publish a plugin with one remote MCP server

Use [Patsnap IP](../../plugins/patsnap-ip/) as a working example. This guide covers two distribution routes. Claude reads a GitHub directory. OpenAI takes a portable ZIP built from that directory. The build keeps the seven workflows together and selects the settings required by each route.

[Quick start for users](../../plugins/patsnap-ip/README.md) · [Field reference](fields.md) · [Review examples](openai-review.example.json) · [Eight public implementations](public-examples.md)

## 1. Pick the right root

| Purpose | Start here | What belongs here |
| --- | --- | --- |
| Repository and marketplace | [Repository README](../../README.md), [Claude catalog](../../.claude-plugin/marketplace.json), [Codex catalog](../../.agents/plugins/marketplace.json) | Installation, language editions, plugin index, shared support and maintenance links |
| Installed plugin | [plugins/patsnap-ip](../../plugins/patsnap-ip) | Its own README, license, manifest files, MCP settings, listing images and skills |
| One skill | [Novelty search](../../plugins/patsnap-ip/skills/ip-novelty-search/) | Trigger, workflow, individual agent metadata, references, scripts and report resources |
| Release preparation | [Packaging script](../../tools/package_plugin.py), [tests](../../tools/test_package_plugin.py), this directory | Checks, examples, platform instructions and links. Keep internal evidence outside the public repository. |

The [Claude pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist#readme-and-license) requires at least 40 words of README prose in the plugin folder, outside code blocks, plus a license file or license field. The repository README remains useful for readers who arrive on GitHub.

## 2. Adapt the example

1. Pick a stable directory, MCP service key and technical package name. Keep the existing identifiers for an upgrade. For another product, replace every product-specific example, policy link, author, icon, service URL and skill. Update the catalog source paths and the test fixture path.
2. Edit [plugin.json](../../plugins/patsnap-ip/plugin.json) first. Mirror its OpenAI interface in the [Codex adapter](../../plugins/patsnap-ip/.codex-plugin/plugin.json). Match the four corresponding links in the [Claude adapter](../../plugins/patsnap-ip/.claude-plugin/plugin.json). Use the [field reference](fields.md) for spelling and limits.
3. Verify the OAuth metadata before editing the [OpenAI profile](../../publishing/openai/mcp.json). Keep its server key and endpoint aligned with [mcp.json](../../plugins/patsnap-ip/mcp.json) and [.mcp.json](../../plugins/patsnap-ip/.mcp.json). This example uses OAuth with dynamic client registration. Client registration, callback acceptance and sign-in still need a live test.
4. Keep skill instructions in the relevant `SKILL.md`. Separate the trigger, inputs, confirmation points, tool calls, failure handling and expected output. Put detailed methods in `references/` and bundled resources in `assets/`. See [skill maintenance](../../SKILL_MAINTENANCE.md).
5. Use the [plugin README](../../plugins/patsnap-ip/README.md) as the user-facing template. Describe access, credits, data sent to each service, local scripts, saved reports, limitations and support. Confirm all claims with the service owner.

## 3. Check a clean checkout

Use Python 3.9 or later and PyYAML 6. Claude Code is needed only for the last two commands. Run in the repository root.

```sh
python3 -m venv /tmp/patsnap-plugin-venv
. /tmp/patsnap-plugin-venv/bin/activate
python -m pip install 'PyYAML>=6,<7'
python tools/package_plugin.py
python -m unittest discover -s tools -p 'test_*.py'
claude plugin validate plugins/patsnap-ip
claude plugin validate .
```

Use Claude Code 2.1.281 or later for directory fields and add `--strict` to treat warnings as errors. The script checks a **repository profile**. It expects one HTTPS OAuth/DCR service, matching client adapters, local square PNG icons, one agent YAML per skill and numeric release versions. These choices keep this template consistent. The platforms support other configurations. Inspect every file and run the relevant client tests before sharing an artifact. Local checks do not assess server behavior, legal commitments or final directory approval.

## 4. Prepare the two deliveries

### Claude

For this reference checkout, use repository `yuhenan-patsnap/plugin-publishing-template`, path `plugins/patsnap-ip` and the intended branch or tag. Enter a branch containing slashes in the branch field. Verify the resolved commit before relying on a result. Check the listing preview, developer verification, connection, data answers, policy attestations, warnings and publishing settings. Treat approval and publication as separate decisions. See [Claude submission](https://claude.com/docs/plugins/submit).

The source configuration retains Patsnap attribution headers. Confirm their acceptance for the target client and organization. Omit them when starting a new integration unless your service owner has verified their need and the platform allows them. Check the large offline HTML report template if the directory requests a manual review. Removing it would change the novelty workflow.

### OpenAI

```sh
python tools/package_plugin.py --output ../plugin-build
python -m zipfile -l ../plugin-build/patsnap-ip-plugin-1.0.3-openai.zip
```

The default build uses the source identity and version for **inspection**. For an existing listing, obtain the exact package name and next version from its owner. Supply them together using `--package-name` and `--version`. The builder rechecks every combined skill name. If one exceeds 64 characters, stop and agree on a shorter identifier and migration plan. Check the original MCP key, endpoint and connected listing before uploading an update.

| Included in the portable ZIP | Kept outside |
| --- | --- |
| Root `plugin.json` with OpenAI presentation and initial review cases, `mcp.json` with public authentication fields, README, license, referenced PNGs and skill runtime files | Marketplace entries, alternate manifests, `.mcp.json`, attribution headers, skill evaluations, build tools, the standalone documentation example and repository artwork |

The builder checks the [OpenAI profile](../../publishing/openai/mcp.json) and writes it as ZIP-root `mcp.json`. For a different product, pass `--plugin plugins/your-product --profile publishing/your-product/mcp.json`. The [Agent Plugins 1.0 schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json) only allows type, URL and headers on a streamable HTTP entry. OpenAI requires an additional server extension. Validate the shared source against the generic schema and check the generated file against the [OpenAI requirements](https://developers.openai.com/plugins/build/plugins#bundled-mcp-servers). It accepts only matching Patsnap ID and version attribution headers in the source and excludes both from the ZIP. A server that depends on such headers needs a separate compatibility review. Public remote MCP submissions disallow nonempty headers. See [OpenAI authentication limitations](https://developers.openai.com/plugins/deploy/submission#authentication-limitations).

## 5. Record evidence before submitting

| Stage | Evidence to keep privately |
| --- | --- |
| Build | Commit, package version, hash, file list and local test results |
| Service | OAuth callback and sign-in, authorized tool list, argument shapes, permissions, error behavior and data flows |
| Portal validation | Organization, selected draft, screenshot of findings, time and resolution for each item |
| Reviewer access | Working demo account, sample data, instructions, demo recording, confirmed tests and release notes |
| Decision | Owner approval for submission, separate publication decision and post-release verification |

For initial MCP review, the default build reads five positive and three negative cases from [plugin.json](../../plugins/patsnap-ip/plugin.json) at `extensions["com.openai"].review.test_cases`. Edit the cases there and keep [the example](openai-review.example.json) in sync for the regression test. The builder reads the manifest only. A build with both `--package-name` and `--version` omits `review` so an existing listing keeps its saved cases.

Run each scenario with the intended account and compare observed tool calls with expected behavior. Supply the demo recording and release notes separately. Keep reviewer access details in the dashboard. [Field rules](fields.md#openai-mcp-review-cases)

[OpenAI submission](https://developers.openai.com/plugins/deploy/submission) · [Submission errors](https://developers.openai.com/plugins/deploy/submission-errors) · [Claude directory](https://claude.com/docs/directory/publish) · [Claude connector criteria](https://claude.com/docs/connectors/building/review-criteria)
