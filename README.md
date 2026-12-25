# OpenAI 与 Claude 插件上架规范

用一个有 7 个技能、1 个远程 MCP 的公开样例，演示如何组织目录、填写清单、验证包内资源和构建 OpenAI ZIP。

**[中文字段手册](docs/publishing/zh-CN.md) · [离线可搜索版（下载后打开）](docs/publishing/handbook.html) · [English guide](docs/publishing/README.md) · [八家公开插件参考](docs/publishing/public-examples.md) · [可运行样例](plugins/patsnap-ip/)**

这是个人维护的开发参考。样例改编自 [Patsnap IP Plugin](https://github.com/patsnap/ip-plugin)，保留上游许可和产品归属。使用真实服务可能需要登录并消耗积分。安装正式版本请使用上游说明。

## 先看哪一份文件

| 任务 | 文件 | 注意事项 |
| --- | --- | --- |
| 首次了解项目 | 本页、[使用说明](plugins/patsnap-ip/README.md) | 仓库首页负责导航，插件说明随包分发。 |
| 配置 Claude | [插件清单](plugins/patsnap-ip/.claude-plugin/plugin.json) · [MCP](plugins/patsnap-ip/.mcp.json) · [市场索引](.claude-plugin/marketplace.json) | 验证目录填写 `plugins/patsnap-ip`，分支填写 `main`。 |
| 配置 OpenAI | [主清单](plugins/patsnap-ip/plugin.json) · [通用 MCP](plugins/patsnap-ip/mcp.json) · [Codex 兼容清单](plugins/patsnap-ip/.codex-plugin/plugin.json) | 主清单中的 OpenAI 扩展整体生效，兼容清单不会补齐缺项。 |
| 创建技能 | [SKILL.md](plugins/patsnap-ip/skills/ip-novelty-search/SKILL.md) · [技能展示](plugins/patsnap-ip/skills/ip-novelty-search/agents/openai.yaml) | 保留输入、确认点、工具调用、失败处理与交付物。 |
| 生成 OpenAI 上传包 | [手动打包步骤](docs/publishing/zh-CN.md) | 单独准备上传目录，压缩目录内的文件。 |
| 准备审核 | [测试用例示例](docs/publishing/openai-review.example.json) · [字段表](docs/publishing/fields.md) | 首次审核包带 5 条正向、3 条负向示例。到主清单的 `extensions["com.openai"].review.test_cases` 修改内容，送审前须验证实际行为。 |

## 准备上传

1. 在仓库外新建空目录。从 `plugins/patsnap-ip/` 复制 `plugin.json`、`README.md`、`LICENSE`、`assets/` 和 `skills/`，排除技能的 `evals/` 和本地缓存。
2. 将 `plugins/patsnap-ip/mcp.json` 复制到上传目录顶层。仅在副本中移除 `headers`，按[手册中的 OpenAI 示例](docs/publishing/zh-CN.md#openai-上传包中的-mcp-示例)补充服务级 `extensions["com.openai"].auth`。核对服务地址、授权配置和初审用例。已有条目升级时沿用原技术包名和 MCP 连接，更新版本号。若要保留后台用例，在上传副本中省略 `review`。
3. 压缩目录内的文件，解压确认 `plugin.json` 和 `mcp.json` 直接位于 ZIP 顶层。审核账号和登录说明只填审核后台。

Claude 直接使用 GitHub 插件目录。安装 Claude Code 后，可在仓库根目录执行以下检查。

```sh
claude plugin validate plugins/patsnap-ip --strict
claude plugin validate . --strict
```

## 来源与改动

样例基于 [Patsnap IP 公开版本](https://github.com/patsnap/ip-plugin/tree/587472ed3fb3c9fecce67de9c460c68261817995)，采用 [Apache License 2.0](LICENSE)。此处增加插件内说明、双平台字段对照、审核示例与打包说明，调整了示例仓库地址、市场标识、OpenAI 展示文案和技能展示配置。原有技能工作流和脚本保持不变。

[Claude 送审清单](https://claude.com/docs/plugins/pre-submission-checklist) · [OpenAI 打包](https://developers.openai.com/plugins/build/plugins) · [OpenAI 送审](https://developers.openai.com/plugins/deploy/submission)
