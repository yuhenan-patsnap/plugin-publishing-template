# Patsnap 插件开发模板

这份模板用 [Patsnap IP](plugins/patsnap-ip/) 演示如何组织一个包含 7 个技能、连接 1 个远程 MCP 服务的插件。改已有插件时，可以按下表找到对应文件。新建插件时，可以从一个最接近业务需求的技能开始。

[查看 7 个技能](plugins/patsnap-ip/skills/) · [插件使用说明](plugins/patsnap-ip/README.md) · [技能维护指南](SKILL_MAINTENANCE.md)

## 想改什么，去哪里改

下表中的文件都在 `plugins/patsnap-ip/` 下。以点开头的是隐藏文件或目录。

| 想改的内容 | 参考文件 | 重点字段或内容 |
| --- | --- | --- |
| 插件标识、版本和简介 | [plugin.json](plugins/patsnap-ip/plugin.json) | `name`、`version`、`description`、`keywords`。区分技术标识 `name` 和用户看到的 `displayName`。 |
| OpenAI 展示信息 | [plugin.json](plugins/patsnap-ip/plugin.json) · [.codex-plugin/plugin.json](plugins/patsnap-ip/.codex-plugin/plugin.json) | 主清单在 `extensions["com.openai"].interface` 中配置名称、简介、图标和示例问题。Codex 兼容清单使用顶层 `interface`，修改后同步核对两处。 |
| Claude 展示信息 | [.claude-plugin/plugin.json](plugins/patsnap-ip/.claude-plugin/plugin.json) | 在顶层修改 `displayName`、`description`、`icon` 和相关链接。注意 Claude 使用 `privacyPolicyUrl`，OpenAI 使用 `privacyPolicyURL`。 |
| MCP 服务 | [mcp.json](plugins/patsnap-ip/mcp.json) · [.mcp.json](plugins/patsnap-ip/.mcp.json) | 核对 `mcpServers` 下的服务名和 `url`。本例中前者使用 `streamable-http`，后者使用 `http`。更换服务时一并检查手动配置示例和自定义请求头。 |
| 插件图标 | [assets/](plugins/patsnap-ip/assets/) · [Claude 图标](plugins/patsnap-ip/.claude-plugin/icon.png) | 更换浅色和深色图标后，核对各清单中的路径和 Claude 的独立图标。 |
| 技能触发条件与工作流程 | [查新技能 SKILL.md](plugins/patsnap-ip/skills/ip-novelty-search/SKILL.md) | 在文件开头的 `description` 里写明何时使用。正文说明需要什么输入、调用哪些工具、何时请用户确认、最终交付什么。 |
| 单个技能的名称和示例问题 | [查新技能 agents/openai.yaml](plugins/patsnap-ip/skills/ip-novelty-search/agents/openai.yaml) | 修改 `interface.display_name`、`short_description` 和 `default_prompt`。 |
| 用户操作指南 | [README.md](plugins/patsnap-ip/README.md) | 说明如何连接服务、适合哪些任务、需要提供什么信息，以及结果如何使用。 |

## 示例修改 · 换一个查新问题

如果只想把[专利查新](plugins/patsnap-ip/skills/ip-novelty-search/)的示例从自行车铰链改成电池散热，编辑该技能的 `agents/openai.yaml`，替换 `interface` 下的 `default_prompt` 即可。

```yaml
  default_prompt: "Use $ip-novelty-search to compare a battery cooling plate with parallel channels against prior art published before 2022."
```

保留 `$ip-novelty-search`，让示例继续指向这个技能。若还需要调整检索步骤或报告内容，再查看同目录的 `SKILL.md` 和它引用的模板。使用真实服务试跑可能需要登录并消耗积分。

## 复用到其他产品

如果把插件目录从 `plugins/patsnap-ip/` 改成 `plugins/patsnap-rd/`，还要更新仓库根目录的 [Claude 索引](.claude-plugin/marketplace.json)、[Codex 索引](.agents/plugins/marketplace.json) 和 [CodeBuddy 索引](.codebuddy-plugin/marketplace.json)。Claude 和 CodeBuddy 的路径写在 `plugins[].source`，Codex 的路径写在 `plugins[].source.path`。

在新目录中搜索 `patsnap-ip`、旧服务地址和旧产品名，逐项核对清单、工具名、技能示例和说明文档。请勿把密钥、令牌或真实客户数据写入样例。

## 来源与许可

模板改编自 [Patsnap IP Plugin](https://github.com/patsnap/ip-plugin/tree/587472ed3fb3c9fecce67de9c460c68261817995)，沿用 [Apache License 2.0](LICENSE)。正式产品的安装与使用请参考[上游仓库](https://github.com/patsnap/ip-plugin)。
