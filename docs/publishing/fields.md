# File and field reference

All plugin paths below start at [plugins/patsnap-ip/](../../plugins/patsnap-ip/). Use [the packaging guide](README.md) for packaging steps and the [public examples](public-examples.md) to compare other layouts.

## Which file wins?

| Consumer | Read this file | Frequent mistake |
| --- | --- | --- |
| Claude plugin directory | [`.claude-plugin/plugin.json`](../../plugins/patsnap-ip/.claude-plugin/plugin.json) plus the plugin README | Updating only the marketplace index, or leaving the user guide above the selected directory |
| OpenAI portable ZIP | [`plugin.json`](../../plugins/patsnap-ip/plugin.json) at the archive root | Supplying part of `extensions["com.openai"]` and expecting missing values to come from the Codex adapter |
| Codex compatibility clients | [`.codex-plugin/plugin.json`](../../plugins/patsnap-ip/.codex-plugin/plugin.json) | Using the portable file’s nesting in the adapter |
| Claude and compatibility clients | [`.mcp.json`](../../plugins/patsnap-ip/.mcp.json) as referenced by the manifest | Declaring a duplicate inline server or storing credentials in a setup example |
| Generic portable MCP client | [`mcp.json`](../../plugins/patsnap-ip/mcp.json) | Adding vendor extensions rejected by the generic MCP schema |
| OpenAI ZIP | Adapt a copy of [mcp.json](../../plugins/patsnap-ip/mcp.json) at the ZIP root. Remove `headers` and add the server authentication extension. | Copying the generic file without OpenAI authentication settings |

When present, the OpenAI extension object supplies **all** OpenAI settings. The compatibility manifest provides a fallback only if that object is absent. For this template, keep the two interface objects identical. In the table, **I** means `extensions["com.openai"].interface` in the portable file and `interface` in the Codex adapter. Claude keys are top-level unless noted.

## Listing fields

| Purpose | OpenAI | Claude | What to check |
| --- | --- | --- | --- |
| Package identity | `name`, `version` | `name`, `version` | Preserve the platform’s package identity on updates. Use a stable slug and a new semantic version for release. Keep any separate listing ID outside shared source. |
| Product name | `I.displayName` | `displayName` | OpenAI requires one line up to 30 characters. Use the product name without a Plugin or MCP suffix. Check the Claude marketplace entry for overrides. |
| Summary | `description`, `I.shortDescription` | `description` | The OpenAI subtitle has a separate 30-character, single-line limit. Keep the package summary specific to actual workflows. |
| Details | `I.longDescription` | Plugin README | OpenAI requires up to 4,000 characters. Mention purpose, audience, access, cost and limits. Claude uses the guide in the selected plugin folder. |
| Attribution | `author.name`, `I.developerName`, `I.category` | `author.name`, `repository`, `license` | Use the verified publisher, up to 80 characters for the OpenAI developer name. Choose a current category from the dashboard. |
| Search | `keywords` | `keywords` | Use a JSON array. For OpenAI keep at most 25 entries. “prior art” is one entry. Remove duplicates and unrelated terms. |
| Starter requests | `I.defaultPrompt` | README examples | OpenAI permits up to three distinct single-line prompts of up to 128 characters each. Omit app mentions. |
| Labels | `I.capabilities` | Describe actions in README | Codex requires an array. Portable submissions can omit it. Use at most 20 labels of at most 120 characters each. |
| Product and docs | `I.websiteURL` | `homepage`, `documentationUrl` | Choose the correct language and product. Link to public user instructions. |
| Customer help | `I.supportURL` | `supportUrl` | Check that users can reach support without repository access. |
| Legal | `I.privacyPolicyURL`, `I.termsOfServiceURL` | `privacyPolicyUrl`, `termsOfServiceUrl` | Use the exact capitalization. OpenAI MCP review requires all four listing URLs, each HTTPS and up to 1,024 characters. Confirm policy coverage with the owner. |
| Main icon | `I.logo` | `icon` | OpenAI and Codex use `./assets/logo.png`. Set Claude’s `icon` to `./.claude-plugin/icon.png`, relative to the plugin root. OpenAI requires a primary icon for submission. |
| Additional icons | `I.composerIcon`, `I.logoDark`, `I.composerIconDark` | Check the Claude preview | Codex requires the composer icon. Dark variants are optional. Use square 512 px PNGs. OpenAI accepts square bitmaps from 48 to 4,096 px with a 5 MiB limit. |

After replacing the main logo, run `cp assets/logo.png .claude-plugin/icon.png` from `plugins/patsnap-ip/`. Check that both images match and that the OpenAI ZIP excludes the Claude copy.

[OpenAI manifest precedence](https://developers.openai.com/plugins/build/plugins#add-openai-specific-metadata) · [Listing and image requirements](https://developers.openai.com/plugins/deploy/submission) · [OpenAI naming guidance](https://developers.openai.com/plugins/plugin-guidelines) · [Claude directory fields](https://code.claude.com/docs/en/plugins/manifest-reference#directory-listing-fields)

## Authentication and server behavior

Read the actual server metadata. For this example the [protected resource](https://connect.patsnap.com/.well-known/oauth-protected-resource/2b0355/logic-mcp) identifies the issuer. The [authorization server](https://auth.patsnap.com/mcp-auth/.well-known/oauth-authorization-server) advertises the endpoints. Discovery alone does not test the client callback, registration or account entitlements.

| Setting | Location and value |
| --- | --- |
| Server name and URL | Use the same key and endpoint in both source files and the ZIP copy. Verify that the service belongs to the publisher and the production domain is accessible. |
| Transport | Set `mcpServers["patsnap-ip"].type` to `http` in the compatibility file and `streamable-http` in the portable file. |
| Authentication | In the ZIP copy of `mcp.json`, set `mcpServers["patsnap-ip"].extensions["com.openai"].auth.type` to `none` for fully anonymous tools, `oauth` for protected tools or `mixed` for a combination. |
| OAuth endpoints | For `oauth` and `mixed`, set `authorizationUrl`, `tokenUrl` and `client.mode` inside the same `auth` object. Use public HTTPS URLs. |
| Registration | `dcr` adds `auth.registrationUrl`. `provided` adds `auth.client.clientId`. For `cimd`, keep only `mode` inside `client`. Confirm the chosen mode with the server owner. |
| Tool definitions | Verify the live tool catalog, titles, descriptions, input types and constraints. Check `readOnlyHint`, `destructiveHint` and `openWorldHint` against real effects. Keep a rationale for review. |
| Enforcement | Test user permissions, cancellation, expired access, rate limits and missing records. Rescan the actual service after changing tool declarations. |

[OpenAI authentication](https://developers.openai.com/plugins/deploy/submission#configure-authentication-for-submission) · [Claude connector review](https://claude.com/docs/connectors/building/review-criteria)

## OpenAI MCP review cases

For a single MCP server, place `review` beside `interface` under `extensions["com.openai"]` in the plugin root [plugin.json](../../plugins/patsnap-ip/plugin.json). Each array item is one case.

| List | First review | Required string fields |
| --- | --- | --- |
| `review.test_cases.positive` | Exactly 5 | `description` (up to 4,000 characters), `prompt`, `tools_triggered` (tool names in one string), `expected_behavior` (observable result) |
| `review.test_cases.negative` | Exactly 3 | `description` (explain why to avoid the call and how to respond), `prompt` |

Each case may include `file_attachment_urls` (array) and `expected_output_url` (string). Use HTTPS links in this template. For multiple servers, declare cases per server in the MCP configuration and omit plugin-level cases. Skills-only plugins are exempt. This example uses one server.

OpenAI accepts partial drafts. Check both lists before submitting. Imported cases are read-only in the dashboard. To revise them, update the package and upload it again. Omitting `test_cases` preserves saved cases. An empty object clears both lists. [OpenAI review fields](https://developers.openai.com/plugins/deploy/submission#configure-onboarding-review-and-publication)

## Skill files

1. Use one folder per workflow in `skills/`. In UTF-8 `SKILL.md`, put `name` and `description` in YAML frontmatter followed by a nonempty body. Keep the name equal to the folder name. OpenAI limits the description to 1,024 characters and the complete `package-name:skill-name` to 64 characters, including the colon.
2. In [agents/openai.yaml](../../plugins/patsnap-ip/skills/ip-novelty-search/agents/openai.yaml), use `interface.display_name` and `interface.short_description`. This template adds a one-sentence `default_prompt` invoking the skill. Optional `icon_small` and `icon_large` resolve from the skill directory. Remove broken optional references or bundle the correct images.
3. Keep runtime references, templates and scripts inside the skill. Check every linked file after building the ZIP, including path case. Keep test data synthetic and unrelated evaluation files out of the portable package.
4. Preserve human confirmation points. Mark external searches, uploads and local file generation in the user guide. Document data destinations and inspect scripts before publishing.

[OpenAI skill errors](https://developers.openai.com/plugins/deploy/submission-errors#skill-errors) · [Claude pre-submission checks](https://claude.com/docs/plugins/pre-submission-checklist)

## Troubleshoot a mismatch

| Symptom | First check | How to verify |
| --- | --- | --- |
| Incomplete review information | Check both arrays in the ZIP-root manifest and the selected MCP draft. | Verify five positive and three negative cases for initial review. Complete other requested review details separately. |
| App icon required | Inspect the portable `I.logo` in the generated ZIP. | Match the exact filename and dimensions. Check the portal preview. |
| Legal links appear blank | Check which manifest won and the spelling of `URL` versus `Url`. | Verify the selected version, branch, commit and preview after revalidation. |
| MCP authentication settings missing | Inspect the server-level extension in the built archive. | Compare against discovery metadata, then test sign-in in the client. |
| Old listing refuses an update | Check the existing package identity, MCP key, URL, version and combined skill names. | Compare with the prior approved artifact before changing any identifier. |
| Claude CLI warns about listing keys | Check the installed version. Claude Code before 2.1.281 can warn about directory-only fields. | Follow the [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference#directory-listing-fields) and validate with a current CLI. |
