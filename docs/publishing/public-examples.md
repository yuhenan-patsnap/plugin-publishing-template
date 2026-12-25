# How eight public plugins organize their files

These examples follow the revisions pinned in [Anthropic’s plugin marketplace](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/.claude-plugin/marketplace.json). Use them to compare layouts. For OpenAI submissions, check the package against the OpenAI requirements linked below.

## Decide what belongs in each README

- [Canva’s plugin README](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva/README.md) describes the package and points to the [repository README](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/README.md) for installation.
- [MongoDB Atlas](https://github.com/mongodb/agent-skills/blob/c370a63b27075008a92134686b24af3817edeb00/plugins/mongodb-atlas/README.md) explains which deployment to choose, how to sign in, and which skills the plugin includes.
- [Stripe](https://github.com/stripe/ai/blob/deae744bc0cbf6034b4b6f22f51c690b71a4e779/README.md) groups installation instructions by client and keeps its [Claude package](https://github.com/stripe/ai/tree/deae744bc0cbf6034b4b6f22f51c690b71a4e779/providers/claude/plugin) in a dedicated subdirectory.

For a plugin distributed separately from its repository, include a short guide in the package. A reader should be able to sign in, try one task, and find privacy and support links using only that guide. Keep build instructions and contributor guidance at the repository root.

## Make each skill easy to find

- [HubSpot Sales](https://github.com/HubSpot/hubspot-mcp-plugins/blob/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/HubSpot-Sales/skills/call-prep/SKILL.md) names a skill after a concrete task, `call-prep`.
- [Notion](https://github.com/makenotion/claude-code-notion-plugin/blob/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651/skills/notion/research-documentation/SKILL.md) groups research instructions under `skills/notion/research-documentation/`.

Use a descriptive task name and show one matching request in the guide. Check which skills each client discovers from the packaged directory.

## Keep client settings in sync

- Figma points [`.mcp.json`](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/.mcp.json) and [`mcp.json`](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/mcp.json) at the same hosted service. Compare server names and URLs when building both files.
- [Slack’s MCP configuration](https://github.com/slackapi/slack-mcp-plugin/blob/6ea15dfc0ae807d72ee61e780ec99e1376d2b095/.mcp.json) includes OAuth settings. Use the client ID and redirect settings registered for your own deployment.
- [Sentry](https://github.com/getsentry/plugin-claude/blob/73e53541d7af21672e27428c7067f4264b8a3d65/README.md) generates its Claude distribution from a shared source and declares the server in its [Claude manifest](https://github.com/getsentry/plugin-claude/blob/73e53541d7af21672e27428c7067f4264b8a3d65/.claude-plugin/plugin.json). If a build generates files, document where to make edits and test that regeneration produces the expected package.

## Platform references

- [Anthropic · Plugin manifest and path rules](https://code.claude.com/docs/en/plugins/manifest-reference)
- [OpenAI · Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [OpenAI · Upload and submit your plugin](https://developers.openai.com/plugins/deploy/submission)
