# Patsnap IP

This example demonstrates cross-platform packaging and uses the public Patsnap IP workflows. For production installation, follow the upstream guide linked below.

Use Patsnap IP to find patent and literature records, assess an invention or review an existing patent search. A connected MCP server supplies the research tools. Installing the plugin also adds seven guided workflows.

## Start with a public record

1. Follow the [installation guide](https://github.com/patsnap/ip-plugin#installation) for your client. Enable the plugin and choose the `patsnap-ip` connection.
2. Sign in to Patsnap in your browser and approve the connection. Your organization determines your tool access. Tool calls may use credits.
3. Start a new chat and ask “Find US6368227B1 and quote the opening of claim 1 with a link to the record.” Check the publication number and passage against the linked record.
4. If the tools are missing, reconnect the server, check permissions and start a new session. If a request failed, check the error and credit balance before retrying. An unavailable source leaves an evidence gap.

## Choose a workflow

| Goal | Skill | What to provide |
| --- | --- | --- |
| Compare prior art | [Novelty search](skills/ip-novelty-search/SKILL.md) | Technical features and a cutoff date |
| Screen possible patent risks | [FTO search](skills/ip-fto-search/SKILL.md) | Product version and target jurisdictions |
| Compare a competitor’s research areas | [Competitive analysis](skills/competitive-patent-analysis/SKILL.md) | Company name and time range |
| Plan portfolio coverage | [Portfolio analysis](skills/ip-portfolio-analysis/SKILL.md) | Project scope and selected competitors |
| Explore invention ideas | [Innovation harvesting](skills/ip-innovation-harvesting/SKILL.md) | Problem, constraints and observed results |
| Map public product evidence to claims | [Evidence of use](skills/ip-eou-investigation/SKILL.md) | Publication numbers and product models |
| Check a search report | [Report review](skills/patent-search-report-reviewer/SKILL.md) | A redacted report and its search strategy |

For example, ask “Compare prior art on a folding hinge with a sliding safety cover published before 2020. Show the passages supporting each match.” Confirm the scope when asked. Check citations, coverage gaps and jurisdiction-specific legal status with a qualified professional before relying on a conclusion.

## Data and local files

The client sends tool inputs such as queries, technical descriptions, publication numbers and selected evidence over HTTPS to `https://connect.patsnap.com/2b0355/logic-mcp`. Use public or redacted examples. Never include credentials or material you lack permission to share. Competitor and evidence-of-use workflows may send search terms to a web search provider configured by your client.

Novelty and FTO workflows can run bundled Python scripts for evidence checks, report preparation or claim selection. Generated files may remain in your workspace. Review their contents before sharing. To disconnect, disable the server in your client and revoke access where available.

[Support](https://help.patsnap.com/hc/en-us) · [Privacy](https://www.patsnap.com/legal/privacy-policy/) · [Terms](https://eureka.patsnap.com/terms-of-service/) · [License](LICENSE)
