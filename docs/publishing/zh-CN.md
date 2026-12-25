# Patsnap 插件上架模板与字段手册

## 01　使用顺序

以 [个人模板仓库的 Patsnap IP 示例](https://github.com/yuhenan-patsnap/plugin-publishing-template) 为例。源码沿用 `patsnap-ip-plugin`、`1.0.3` 和原来的 7 个技能。OpenAI 展示名为 **Patsnap IP**，Claude 沿用 **Patsnap IP Plugin**。个人样板保留上游著作权和产品归属。请按自己的发布身份调整名称、域名、服务和权限。

| 你要做什么 | 先看哪个文件 | 核对重点 |
| --- | --- | --- |
| 给研发分配工作 | [项目索引](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/README.md) | 先看插件根的 README，再看清单、认证、技能和构建。 |
| 复用到 R&D 等其他插件 | [目录与操作指南](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/docs/publishing/README.md) | 替换产品、标识、MCP、文案、权限和例子，保留本产品的技能。 |
| 改图标、隐私政策或名称 | [OpenAI](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/plugin.json) · [Claude](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.claude-plugin/plugin.json) · [Codex](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.codex-plugin/plugin.json) | 逐字段核对大小写和加载优先级。 |
| 为 Claude 准备目录 | [插件说明](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/README.md) · [连接配置](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.mcp.json) | GitHub 插件路径选择 `plugins/patsnap-ip`。分支栏单独填分支名，检查解析出的提交。 |
| 为 OpenAI 生成 ZIP | [构建脚本](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/tools/package_plugin.py) · [发布用 MCP](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/publishing/openai/mcp.json) | 运行构建脚本。直接下载整仓 ZIP 或压缩插件目录都会带入额外配置。 |
| 准备后台验收 | [5 条正例和 3 条反例](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/docs/publishing/openai-review.example.json) | 默认打包时从主清单读取 8 条示例。送审前逐条实测，审核账号只填后台。 |

**先分清三件事。** 描述能不能被平台读到取决于清单位置。账号能不能接通取决于服务端和 OAuth 实测。能不能送审还受平台身份、审核资料、条款与目录检查影响。


## 02　目录与文件职责

```text
plugin-publishing-template/
├── README.md                               仓库介绍、安装、导航
├── LICENSE                                项目许可
├── .claude-plugin/marketplace.json         Claude 市场索引
├── .agents/plugins/marketplace.json        Codex 市场索引
├── docs/publishing/                        字段表、送审用例和外部样例
├── publishing/openai/mcp.json              只供 OpenAI 打包使用
├── tools/                                  构建和回归测试
└── plugins/patsnap-ip/                     Claude 提交路径、通用插件根
    ├── README.md / LICENSE                 随插件分发
    ├── plugin.json                         主清单、OpenAI 展示信息与初审用例
    ├── mcp.json                            通用 Agent Plugins 配置
    ├── .claude-plugin/plugin.json          Claude 目录与客户端
    ├── .claude-plugin/icon.png             Claude 目录图标（主图副本）
    ├── .codex-plugin/plugin.json           Codex 兼容清单
    ├── .mcp.json                           兼容客户端的 MCP 配置
    ├── .codebuddy-plugin/ .qwenwork-plugin/  其他客户端
    ├── assets/                             OpenAI、Codex 等使用的主图和深色图
    └── skills/<slug>/
        ├── SKILL.md                        名称、触发条件、步骤、确认点、输出
        ├── agents/openai.yaml              技能展示、可选图标、默认提示
        ├── references/                     方法与说明
        ├── scripts/                        实际使用的可读脚本
        ├── assets/                         报告等运行资源
        └── evals/                          回归样本，构建 OpenAI ZIP 时排除
```

**两份 README 怎么分工？** 仓库首页服务于首次访问者，讲产品、目录、安装、更新和维护入口。插件 README 服务于只拿到插件目录的人，按用途、登录、首个例子、技能选择、数据与费用、支持和政策的顺序写。技能文件只负责具体工作流。不要在三处维护相同的整篇说明。

公开仓库只放公开材料。发布证据、内部截图、客户数据、审核账号、口令和联调日志留在受控位置。目录审核表不能仅凭示例推定数据留存、训练用途或服务器地区。


## 03　字段对照和必填条件

下文的相对路径以 `plugins/patsnap-ip/` 为起点。**送审必需**表示公开提交时要具备，草稿上传可能先通过。**条件必需**只适用于相应的包格式或认证方式。**建议**表示模板的维护约定。示例以包含远程 MCP 的 Patsnap IP 为准。

### 先确定平台读取哪份文件

| 入口 | 读取位置 | 修改原则 |
| --- | --- | --- |
| OpenAI 通用包 | ZIP 顶层 `plugin.json`、`mcp.json`、`skills/` | 将插件内容单独打包。只要 `extensions["com.openai"]` 是对象，OpenAI 就使用整个对象，不会从 Codex 兼容文件补齐缺失字段。 |
| Codex 兼容包 | `.codex-plugin/plugin.json` 的 `interface`、`skills` 和 `mcpServers` | 使用旧格式时，按路径读取 `./skills/` 与 `./.mcp.json`。本模板保留兼容清单，修改目录资料时同步检查。 |
| Claude 目录 | GitHub 的 `plugins/patsnap-ip`，内含 `.claude-plugin/plugin.json`、`.mcp.json`、`README.md` | 只提交一个插件目录。仓库顶层 `.claude-plugin/marketplace.json` 供 Claude Code 市场安装，`source` 指向 `./plugins/patsnap-ip`。 |

依据见 [OpenAI 清单读取顺序](https://developers.openai.com/plugins/build/plugins#add-openai-specific-metadata)、[Claude 插件结构](https://claude.com/docs/plugins/build) 和 [Claude Code 市场配置](https://code.claude.com/docs/en/plugins/create-marketplace)。

**排查示例**　当后台提示缺少图标，先解压实际上传包，查根清单中的主图引用，再验证相对路径是否指向包内图片、文件名大小写是否完全一致。若只有兼容清单写了图标，修复根清单后重新生成 ZIP。隐私政策链接缺失也按同样顺序检查。

### 对照填写目录字段

表中 OpenAI 的 `I` 代表根清单的 `extensions["com.openai"].interface`，兼容清单直接用 `interface`。Claude 一列均从 `.claude-plugin/plugin.json` 顶层开始。大小写按列原样保留。

| 用途 | OpenAI | Claude | 必要性与填写方式 |
| --- | --- | --- | --- |
| 技术标识 | `name` | `name` | 两边保留稳定标识。新项目建议使用小写英文、数字和单连字符，最长 64 字符。升级已有 OpenAI 条目须匹配原包名，旧条目专用值只用于对应发布包。 |
| 版本 | `version` | `version` | OpenAI 送审必需，采用语义化版本。Claude 声明后每次正式发版递增。检查生成的 ZIP，避免只改了仓库记录。 |
| 显示名 | `I.displayName` | `displayName` | OpenAI 送审必需，单行，最多 30 字符。本例 OpenAI 为 `Patsnap IP`，Claude 保留 `Patsnap IP Plugin`。[OpenAI 命名规范](https://developers.openai.com/plugins/plugin-guidelines)要求避免 Plugin、MCP 等后缀。同步检查 Claude 市场条目的同名字段，它可覆盖插件显示名。 |
| 简介和详情 | `I.shortDescription`、`I.longDescription` | `description`、插件 README | OpenAI 送审均必需，副标题单行最多 30 字符，长介绍最多 4,000 字符。说明目标用户、任务、登录条件和限制。包级 `description` 另作摘要。 |
| 发布者和分类 | `I.developerName`、`I.category` | `author.name` | OpenAI 送审必需，开发者名单行最多 80 字符，与验证身份一致。分类从平台列表选择，如 `Productivity`。Claude 建议填写作者。 |
| 发现词 | `keywords` | `keywords` | 可选。OpenAI 公开送审最多 25 项。按数组元素计数，`["prior art", "patent search"]` 算两项。建议去重，不对 Claude 套用该上限。 |
| 示例和能力 | `I.defaultPrompt`、`I.capabilities` | README 示例 | 提示可选，最多 3 条，各不超过 128 字符，单行、互异、无应用 @ 提及。能力标签最多 20 项，每项最多 120 字符。Codex 格式要求能力数组，无标签用 `[]`。 |
| 官网和支持 | `I.websiteURL`、`I.supportURL` | `homepage`、`supportUrl` | 含远程 MCP 时，OpenAI 送审要求这两项和下列两项。每条 HTTPS 链接最多 1,024 字符，公开可访问，发布者信息相符。 |
| 隐私和条款 | `I.privacyPolicyURL`、`I.termsOfServiceURL` | `privacyPolicyUrl`、`termsOfServiceUrl` | Claude 建议明确填写。确认政策覆盖实际服务和数据用途，另用 `documentationUrl` 链到正确语言的使用指南，避免平台从其他链接推断。 |
| 目录主图 | `I.logo`、`I.composerIcon` | `icon` | OpenAI 送审前须有主图，Codex 格式两项均必需。本模板的 OpenAI 和 Codex 使用 `./assets/logo.png`，Claude 的 `icon` 使用 `./.claude-plugin/icon.png`。两个路径都从插件根目录计算。 |
| 深色图 | `I.logoDark`、`I.composerIconDark` | 无对应要求 | 可选。建议使用方形 PNG，边长 512 像素。OpenAI 要求位图边长 48 至 4,096 像素，单张不超过 5 MiB。 |

**更换主图**　在 `plugins/patsnap-ip/` 下替换 `assets/logo.png`，执行 `cp assets/logo.png .claude-plugin/icon.png` 同步副本。使用 Claude 推荐路径可避免 `ICON_PLACED_ELSEWHERE` 提示。OpenAI ZIP 只包含 OpenAI 引用的图标。

字段依据见 [OpenAI 送审字段与图标](https://developers.openai.com/plugins/deploy/submission#listing-metadata) 和 [Claude 目录专用字段](https://code.claude.com/docs/en/plugins/manifest-reference#directory-listing-fields)。Claude Code 运行时忽略目录专用字段。低于 2.1.281 的验证器可能提示未知字段，先核对版本再决定是否修改。

### 插件文档与技能

- **Claude 送审必需**。仓库顶层 README 可保留作导航。插件目录另放 `README.md`，正文至少 40 个词，代码块不计。目录内放 `LICENSE` 或在 Claude 清单声明 `license`。说明登录、积分、传给 Patsnap 的检索条件和技术文本、查新与 FTO 使用的本地 Python 脚本、报告用途和支持渠道。数据保留期限以实际政策为准。[Claude 送审清单](https://claude.com/docs/plugins/pre-submission-checklist#readme-and-license)
- **含技能时必查**。每个 `skills/<技能名>/SKILL.md` 以 UTF-8 保存，开头用两行 `---` 包裹 YAML。写明唯一的 `name`、描述触发场景的字符串 `description` 和非空正文。OpenAI 限描述 1,024 字符，`包名:技能名` 连冒号最多 64 字符。用最终包名重算。技能的 `agents/openai.yaml` 只描述该技能，不能替代插件主图。[OpenAI 技能校验](https://developers.openai.com/plugins/deploy/submission-errors#skill-errors)
- **建议把运行材料留在插件内**。详细方法放技能的 `references/`，模板放 `assets/`，可读源码放 `scripts/`。在正文说明何时读取、哪些步骤要用户确认、工具失败时如何停止并恢复。运行时只依赖插件内文件，避免软链接和跳出插件目录的路径。把研发说明、审查报告、测试录屏和构建产物留在交付目录外，防止安装时把无关材料发给用户。

### MCP、服务端与后台分工

| 负责位置 | 操作和验收条件 |
| --- | --- |
| Claude 的 `.mcp.json` | 在 `mcpServers["patsnap-ip"]` 填 `type: "http"` 和生产 HTTPS 的 `url`。使用浏览器授权。不得把真实口令或令牌写进示例、请求头或仓库。 |
| OpenAI 包内 `mcp.json` | 使用 `type: "streamable-http"`。固定地址服务每次上传都要在该服务的 `extensions["com.openai"].auth` 声明 `type`。全匿名用 `none`，全登录用 `oauth`，两者并存用 `mixed`。公开远程 MCP 不支持非空 `headers`。 |
| OAuth 配置 | `oauth` 与 `mixed` 均要写 HTTPS 的 `authorizationUrl`、`tokenUrl` 和 `client.mode`。选 `dcr` 另写 `auth.registrationUrl`，选 `provided` 另写 `client.clientId`，选 `cimd` 则 `client` 内只写 `mode`。验证实际回调和授权，发现端点不能代替联调。 |
| MCP 服务端 | 核对 `tools/list` 中工具名、标题、描述、参数和读写边界。Claude 工具名最多 64 字符，按行为标注只读或破坏性。OpenAI 要求逐工具明确 `readOnlyHint`、`destructiveHint`、`openWorldHint`。保留判断依据，按后台要求填写。改服务后重新扫描。 |
| OpenAI 后台 | 核验发布身份、域名、授权、工具扫描和技能扫描。远程 MCP 初审准备 5 个正例、3 个反例、演示录像链接和版本说明。测试账号凭据仅填审核后台。 |
| Claude 后台 | 自营 MCP 建议同组织先核对独立连接器，再用相同地址关联插件。选择仓库、插件路径和分支，验证当前提交，复核展示、数据处理和声明。推送新提交后重新验证，发布前确认自动发布设置。 |

### OpenAI 首次 MCP 审核测试用例

**首次送审须有 5 条正向、3 条负向用例。** 一条用例对应一个审核场景。每个用户问题只算一条，即使需要调用多个工具。OpenAI 允许先传不完整的草稿。本模板默认在本地按初审数量和字段检查。

在 `plugins/patsnap-ip/plugin.json` 中编辑 `extensions["com.openai"].review.test_cases`。`review` 与 `interface` 同级。单个 MCP 服务可按此方式填写。多个 MCP 服务要在 MCP 配置中逐个声明，不能同时填写插件级用例。纯技能插件无需提供这组用例。

| 用例 | 必填字段（字符串） | Patsnap IP 示例 |
| --- | --- | --- |
| `positive`，5 条 | `description` 场景说明，最长 4,000 字符。另填 `prompt`、`tools_triggered`、`expected_behavior`。 | 查询 US6368227B1 的权利要求 1。预期调用 `search_patent, fetch_patent`，引用原文并说明动作。 |
| `negative`，3 条 | `prompt` 填问题，`description` 写明不应调用的理由和预期回答。 | 用户只要求翻译已有句子，直接翻译，无需调用 Patsnap。 |

两类用例均可附 `file_attachment_urls`（附件链接数组）和 `expected_output_url`（示例输出链接字符串）。本模板检查链接是否使用 HTTPS。请使用公开或脱敏的测试材料，审核账号和登录说明仅在后台填写。

**验收**　解压上传包，检查顶层 `plugin.json` 中两个数组的长度。上传后在对应版本的 Review information 核对导入结果，并用审核账号实测。导入的用例在后台只读，需修改清单并重新上传。省略 `test_cases` 会保留已存用例，传入空对象 `{}` 会清空两组。[OpenAI 审核用例字段说明](https://developers.openai.com/plugins/deploy/submission#configure-onboarding-review-and-publication)

认证、测试和发布依据见 [OpenAI 提交流程](https://developers.openai.com/plugins/deploy/submission)、[OpenAI 最终校验](https://developers.openai.com/plugins/deploy/submission-errors#final-directory-submission)、[Claude 连接器检查](https://claude.com/docs/connectors/building/review-criteria)、[Claude 目录发布](https://claude.com/docs/directory/publish) 和 [Claude 插件提交](https://claude.com/docs/plugins/submit)。


## 04　三份 MCP 配置怎么用

| 文件 | 谁读取 | 需要维护什么 |
| --- | --- | --- |
| [plugins/patsnap-ip/.mcp.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.mcp.json) | Claude、部分兼容客户端 | `http`、同一服务名和 URL，保留 IP 现有来源标识。自定义请求头需确认平台实际放行情况，新产品不要盲目复制。 |
| [plugins/patsnap-ip/mcp.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/mcp.json) | 通用 Agent Plugins 客户端 | `streamable-http`。沿用主分支的通用格式及来源标识。 |
| [publishing/openai/mcp.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/publishing/openai/mcp.json) | 打包脚本把它写成 ZIP 顶层 `mcp.json` | 同一服务名和地址，带 OpenAI OAuth 声明。公开版去掉固定请求头，正式发布前确认服务不依赖这些头。 |

**拆开的原因。** [Agent Plugins 1.0 的 MCP Schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json) 对流式 HTTP 项只允许 `type`、`url`、`headers`。[OpenAI](https://developers.openai.com/plugins/build/plugins#bundled-mcp-servers) 要求在该项增加 `extensions["com.openai"].auth`，公开提交还[不接受非空 headers](https://developers.openai.com/plugins/deploy/submission#authentication-limitations)。通用配置用通用 Schema 验证，OpenAI 成品按平台扩展要求检验。拿错校验器会把必要扩展报成未知字段。

IP 的三个 OAuth 地址来自[受保护资源元数据](https://connect.patsnap.com/.well-known/oauth-protected-resource/2b0355/logic-mcp)指定的[授权服务器元数据](https://auth.patsnap.com/mcp-auth/.well-known/oauth-authorization-server)。本次复核了端点和 S256 声明，未进行平台回调或客户端注册。切换 R&D、生命科学等服务时按各自地址重新核实。

**服务端检查清单**  每个工具逐项保存名称、标题、用途、入参正式类型和必填项、数据发送目标、读写及破坏性、是否访问外部、错误返回、权限、测试结果和证据。服务端问题需要更新真实的工具定义并重扫，修改 ZIP 中的文案不会影响线上工具。


## 05　从源码构建与复用

在独立目录克隆样板仓库，使用 Python 3.9+ 和 PyYAML 6。以下命令只在本地检查、构建，没有上传动作。

```sh
git clone --single-branch --branch main https://github.com/yuhenan-patsnap/plugin-publishing-template.git patsnap-plugin-template
cd patsnap-plugin-template
python3 -m venv ../patsnap-template-venv
. ../patsnap-template-venv/bin/activate
python -m pip install 'PyYAML>=6,<7'
python tools/package_plugin.py
python -m unittest discover -s tools -p 'test_*.py'
python tools/package_plugin.py --output ../plugin-build
python -m zipfile -l ../plugin-build/patsnap-ip-plugin-1.0.3-openai.zip
claude plugin validate plugins/patsnap-ip --strict
claude plugin validate . --strict
```

**输出目录**　ZIP 顶层只有 `plugin.json`、`mcp.json`、`README.md`、`LICENSE`、`assets/` 和 `skills/`。完整源码 ZIP 用于开发交接，两者不要混用。构建器只支持当前的单服务 OAuth DCR、PNG、各技能均有 agent YAML 的项目约定。多服务、匿名、静态注册等场景要按实际接入改构建器和测试。

### 套用到 R&D 的具体改法

| 顺序 | R&D 中检查哪里 | 示例动作 |
| --- | --- | --- |
| 1 | [主清单](https://github.com/patsnap/engineering-plugin/blob/ff13a07d4495c9247fc52e03c3e7491a680411d1/plugins/patsnap-rd/plugin.json) | 保留 `patsnap-rd-plugin`、原语言和其他客户端扩展。关键词原有 28 项，合并近义词后控制在 25 项内。 |
| 2 | [Codex 兼容文件](https://github.com/patsnap/engineering-plugin/blob/ff13a07d4495c9247fc52e03c3e7491a680411d1/plugins/patsnap-rd/.codex-plugin/plugin.json) | 将本产品的长描述、四个链接、四个图标字段和示例同步到主清单。展示名可用 `Patsnap R&D`，副标题可用 `Engineering & cost analysis`。 |
| 3 | `plugins/patsnap-rd/README.md` | 写清 5 个技能、DeepCost 上传的 BOM 与图纸、实际收费和确认点。不要照抄 IP 的技能清单或承诺全只读。 |
| 4 | 三份 MCP 文件 | 服务名用 `patsnap-rd`，实际地址为 `https://connect.patsnap.com/cfbe24/logic-mcp`。换掉 IP 的地址并核对认证。 |
| 5 | 工具和回归测试 | 构建脚本用 `--plugin plugins/patsnap-rd --profile publishing/openai/mcp.json` 指定路径。测试中按本产品替换样例技能、MCP key 和预期结果。 |
| 6 | 审核后台 | 先选择新条目或原条目，再检查发布身份、工具、演示、声明与测试，保留当前提交号和截图。 |

**升级旧条目**　示例使用通用技术名。使用 `--package-name` 和 `--version` 可指定原条目身份和新版版本号。两项同时指定时，脚本省略 `review`，保留后台原有用例。必须重新检查组合后的技能名称长度，任何一个超出 64 字符就先确认迁移方案。不要将一个产品的条目标识用于另一个产品。


## 06　验证与留档

| 环节 | 记录内容 | 负责人 |
| --- | --- | --- |
| 本地构建 | 源码提交、包名、版本、哈希、回归测试及归档文件清单 | 研发 |
| MCP 联调 | 真实授权、回调、工具注解、失败处理和最小权限 | 服务负责人 |
| 官网预检 | 草稿或来源版本、截图、原始提示、影响阶段和处理结论 | 上架负责人 |
| 合规 | 确认数据范围、留存、外部服务、隐私政策和适用地区 | 服务与合规负责人 |
| 发布 | 确认送审授权、发布决策和上线后复测 | 发布负责人 |

保留旧规则版本和上一次获批的清单。截图、用户数据、账号和内部判断应在受控位置记录，避免提交到公开仓库。


## 07　八家公司的公开做法

按 [Anthropic 官方插件市场清单](https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/.claude-plugin/marketplace.json) 指向的提交读取厂商仓库。表中链接固定到相应版本，可直接核对源码。这些样本展示 Claude 插件如何组织文件，不能据此推断它们通过了 OpenAI 上架审核。

### README 怎么放

八个样本中，四个把仓库根用作插件根。另四个从子目录发布，其中 Canva 和 MongoDB Atlas 两层都有 README，Stripe 和 HubSpot Sales 只在仓库根提供 README。

Patsnap 采用子目录发布时，建议保留两层 README。仓库首页给维护者提供插件索引、版本和构建入口。插件目录的 README 让只拿到插件包的用户也能完成首次使用，写清登录条件、可用能力、示例、数据去向和支持链接。共享内容只维护一份，跨目录链接优先使用可独立打开的 HTTPS 地址。

### 可以直接对照的文件

八个样本都在各自的插件根放置 `.claude-plugin/plugin.json`。点击插件名称看目录，点击「清单」或「MCP」看具体配置。

| 插件及插件根 | README 组织 | 清单与远程服务 | 技能示例 |
|---|---|---|---|
| [Canva](https://github.com/canva-sdks/canva-skills/tree/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva)<br>`plugins/canva` | 插件 README 说明包的组成，安装步骤见仓库 README。 [仓库](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/README.md) · [插件](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva/README.md) | [清单](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva/.claude-plugin/plugin.json) · [MCP](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva/.mcp.json)<br>另有 `.codex-plugin/plugin.json`，共用 `skills/`。 | [`brand-check`](https://github.com/canva-sdks/canva-skills/blob/bfcbc681560f6031e9949ea52f81e20beb87e39e/plugins/canva/skills/brand-check/SKILL.md) |
| [MongoDB Atlas](https://github.com/mongodb/agent-skills/tree/c370a63b27075008a92134686b24af3817edeb00/plugins/mongodb-atlas)<br>`plugins/mongodb-atlas` | 插件 README 区分托管与自建，列明认证和技能。仓库 README 讲安装。 [仓库](https://github.com/mongodb/agent-skills/blob/c370a63b27075008a92134686b24af3817edeb00/README.md) · [插件](https://github.com/mongodb/agent-skills/blob/c370a63b27075008a92134686b24af3817edeb00/plugins/mongodb-atlas/README.md) | [清单](https://github.com/mongodb/agent-skills/blob/c370a63b27075008a92134686b24af3817edeb00/plugins/mongodb-atlas/.claude-plugin/plugin.json)<br>Claude 清单内联 `mcpServers`，Codex 有单独清单。 | [`mongodb-connection`](https://github.com/mongodb/agent-skills/blob/c370a63b27075008a92134686b24af3817edeb00/plugins/mongodb-atlas/skills/mongodb-connection/SKILL.md) |
| [Stripe](https://github.com/stripe/ai/tree/deae744bc0cbf6034b4b6f22f51c690b71a4e779/providers/claude/plugin)<br>`providers/claude/plugin` | 仓库 README 分客户端说明安装，插件目录无独立 README。 [仓库](https://github.com/stripe/ai/blob/deae744bc0cbf6034b4b6f22f51c690b71a4e779/README.md) | [清单](https://github.com/stripe/ai/blob/deae744bc0cbf6034b4b6f22f51c690b71a4e779/providers/claude/plugin/.claude-plugin/plugin.json) · [MCP](https://github.com/stripe/ai/blob/deae744bc0cbf6034b4b6f22f51c690b71a4e779/providers/claude/plugin/.mcp.json)<br>按客户端组织发布目录。 | [`stripe-best-practices`](https://github.com/stripe/ai/blob/deae744bc0cbf6034b4b6f22f51c690b71a4e779/providers/claude/plugin/skills/stripe-best-practices/SKILL.md) |
| [HubSpot Sales](https://github.com/HubSpot/hubspot-mcp-plugins/tree/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/HubSpot-Sales)<br>`HubSpot-Sales` | 仓库 README 是插件索引和安装指南，插件目录无独立 README。 [仓库](https://github.com/HubSpot/hubspot-mcp-plugins/blob/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/README.md) | [清单](https://github.com/HubSpot/hubspot-mcp-plugins/blob/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/HubSpot-Sales/.claude-plugin/plugin.json) · [MCP](https://github.com/HubSpot/hubspot-mcp-plugins/blob/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/HubSpot-Sales/.mcp.json)<br>按业务工作流划分技能。 | [`call-prep`](https://github.com/HubSpot/hubspot-mcp-plugins/blob/a0c59600fc1ddcf03ceca71aebf0c28aa55f49e3/HubSpot-Sales/skills/call-prep/SKILL.md) |
| [Figma](https://github.com/figma/mcp-server-guide/tree/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3)<br>`./` | 仓库根兼作插件根，README 按客户端介绍连接和使用。 [仓库](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/README.md) | [清单](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/.claude-plugin/plugin.json) · [MCP](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/.mcp.json) · [mcp.json](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/mcp.json)<br>同目录另有 `plugin.json` 和 `mcp.json`，两个 MCP 文件指向相同的远程服务。 | [`figma-design-to-code`](https://github.com/figma/mcp-server-guide/blob/43a06ff1738935ad5c3d9b0437b5373aaf45cdc3/skills/figma-design-to-code/SKILL.md) |
| [Slack](https://github.com/slackapi/slack-mcp-plugin/tree/6ea15dfc0ae807d72ee61e780ec99e1376d2b095)<br>`./` | 仓库根兼作插件根，README 按客户端区分安装方式。 [仓库](https://github.com/slackapi/slack-mcp-plugin/blob/6ea15dfc0ae807d72ee61e780ec99e1376d2b095/README.md) | [清单](https://github.com/slackapi/slack-mcp-plugin/blob/6ea15dfc0ae807d72ee61e780ec99e1376d2b095/.claude-plugin/plugin.json) · [MCP](https://github.com/slackapi/slack-mcp-plugin/blob/6ea15dfc0ae807d72ee61e780ec99e1376d2b095/.mcp.json)<br>Claude 的配置带 OAuth 客户端信息，Codex 清单单独维护。 | [`slack-messaging`](https://github.com/slackapi/slack-mcp-plugin/blob/6ea15dfc0ae807d72ee61e780ec99e1376d2b095/skills/slack-messaging/SKILL.md) |
| [Sentry](https://github.com/getsentry/plugin-claude/tree/73e53541d7af21672e27428c7067f4264b8a3d65)<br>`./` | 仓库根兼作插件根，README 标明从 `sentry-for-ai` 生成发布仓库。 [仓库](https://github.com/getsentry/plugin-claude/blob/73e53541d7af21672e27428c7067f4264b8a3d65/README.md) | [清单](https://github.com/getsentry/plugin-claude/blob/73e53541d7af21672e27428c7067f4264b8a3d65/.claude-plugin/plugin.json)<br>Claude 清单内联 `mcpServers`。 | [`sentry-debug-issue`](https://github.com/getsentry/plugin-claude/blob/73e53541d7af21672e27428c7067f4264b8a3d65/skills/sentry-debug-issue/SKILL.md) |
| [Notion](https://github.com/makenotion/claude-code-notion-plugin/tree/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651)<br>`./` | 仓库根兼作插件根，README 汇总功能、命令和安装。 [仓库](https://github.com/makenotion/claude-code-notion-plugin/blob/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651/README.md) | [清单](https://github.com/makenotion/claude-code-notion-plugin/blob/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651/.claude-plugin/plugin.json) · [MCP](https://github.com/makenotion/claude-code-notion-plugin/blob/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651/.mcp.json)<br>技能目录有额外一层 `notion/`。 | [`notion/research-documentation`](https://github.com/makenotion/claude-code-notion-plugin/blob/9847f2aa1a15f25df35ed1fb7b4557dbb60cd651/skills/notion/research-documentation/SKILL.md) |

### 复用时保留哪些差异

- **插件根和仓库根分别看。** [Claude Code 清单规范](https://code.claude.com/docs/en/plugins/manifest-reference) 按插件根解析组件路径。`skills/` 与 `.claude-plugin/` 同级，运行时资源留在插件目录内。仓库首页另设 README 是维护建议，Claude 目录本身要求插件根说明。
- **共享服务地址，分别声明认证。** 六个样本使用 `.mcp.json`，两个在 Claude 清单内联。一个客户端对同名服务选定一个定义，避免重复配置。其他公司的 OAuth 客户端标识、回调端口、专用请求头只适用于它们的部署。
- **区分模板与实际提交。** 按 [OpenAI 打包规范](https://developers.openai.com/plugins/build/plugins#add-openai-specific-metadata) 独立检查 OpenAI 生效清单、图标和认证。以 Sentry 的发布方式为参考，公共名称、版本、链接若需跨多个文件复用，可在构建时生成或在测试中比对，避免手动修改漏项。


## 08　可复制的文件样例

以下是仓库中真实文件的内容。新产品需要替换所有身份、服务、说明和用例。默认 ZIP 包含主清单里的 8 条审核示例。实测后再送审。

### 随包说明

[plugins/patsnap-ip/README.md](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/README.md)

```md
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
```

### OpenAI 主清单

[plugins/patsnap-ip/plugin.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/plugin.json)

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "patsnap-ip-plugin",
  "version": "1.0.3",
  "description": "Patent search, analytics and IP intelligence in your AI assistant, for prior art, FTO, landscapes and more. Every finding traceable to its source.",
  "keywords": [
    "Patsnap",
    "intellectual property",
    "patent search",
    "patent analysis",
    "literature search",
    "prior art",
    "novelty search",
    "FTO",
    "freedom to operate",
    "claim chart",
    "evidence of use",
    "patent portfolio",
    "competitive patent analysis",
    "invention harvesting"
  ],
  "author": {
    "name": "Patsnap"
  },
  "homepage": "https://open.patsnap.com/?from=github",
  "repository": "https://github.com/yuhenan-patsnap/plugin-publishing-template",
  "license": "Apache-2.0",
  "extensions": {
    "com.openai": {
      "interface": {
        "displayName": "Patsnap IP",
        "shortDescription": "Patent & literature research",
        "longDescription": "Search patents and scientific literature by topic, publication number or Boolean query. Inspect claims and legal events, compare technical features with prior art and follow links to source records.\n\nUse the guided workflows for novelty and freedom-to-operate searches, competitor research, portfolio planning, invention harvesting, evidence of use and search report review. Check supporting passages and any gaps in coverage before drawing conclusions.\n\nSign in with a Patsnap account. Tool availability depends on your permissions and calls may use credits. Share only authorized material. Consult a qualified professional for legal advice.",
        "developerName": "Patsnap",
        "category": "Productivity",
        "capabilities": [],
        "websiteURL": "https://open.patsnap.com/?from=github",
        "supportURL": "https://help.patsnap.com/hc/en-us",
        "privacyPolicyURL": "https://www.patsnap.com/legal/privacy-policy/",
        "termsOfServiceURL": "https://eureka.patsnap.com/terms-of-service/",
        "logo": "./assets/logo.png",
        "logoDark": "./assets/logo-dark.png",
        "composerIcon": "./assets/logo.png",
        "composerIconDark": "./assets/logo-dark.png",
        "defaultPrompt": [
          "Find US patent publications about folding bicycle hinges published before 2020.",
          "Compare the features of a sliding hinge lock with the closest prior art.",
          "Check the claim text and legal events for US6368227B1."
        ]
      },
      "review": {
        "test_cases": {
          "positive": [
            {
              "description": "Search for published patent documents within a date range and jurisdiction.",
              "prompt": "Using Patsnap, find up to three US patent publications about folding bicycle frame hinges published from 2015 through 2020. Report the publication number, title and publication date for each match.",
              "tools_triggered": "search_patent",
              "expected_behavior": "Return up to three matching US records with their publication dates and source identifiers. Apply the filter to publication dates. Explain any shortfall or access issue without inventing records."
            },
            {
              "description": "Check a statement against the text of a specific published patent claim.",
              "prompt": "Look up US6368227B1 in Patsnap. Read claim 1 and explain the movements it describes. Cite the claim and distinguish its wording from your explanation.",
              "tools_triggered": "search_patent, fetch_patent",
              "expected_behavior": "Resolve the publication to its Patsnap record, retrieve the claim and cite US6368227B1, claim 1. Limit the explanation to the retrieved text. Flag unavailable claim text rather than relying on the abstract."
            },
            {
              "description": "Inspect the recorded legal events for a public patent.",
              "prompt": "Find US6368227B1 in Patsnap and check its legal event history. List up to three events in date order, with the event labels and dates exactly as recorded.",
              "tools_triggered": "search_patent, fetch_patent_lifecycle",
              "expected_behavior": "Identify the requested record and report only dated events found in its history. Distinguish missing records from a failed lookup. Do not infer an enforceability or freedom-to-operate opinion."
            },
            {
              "description": "Find scientific literature and verify a summary against an abstract.",
              "prompt": "Use Patsnap to find up to three papers on sit-stand desks and office ergonomics. Open a matching record with an abstract and summarize its reported findings in two sentences. Include the title, publication year and DOI if available.",
              "tools_triggered": "search_literature, fetch_literature",
              "expected_behavior": "Identify one retrieved paper and distinguish its abstract from the result list. Report the available citation details and summarize only the abstract. Flag a missing abstract or DOI explicitly."
            },
            {
              "description": "Extract technical features from a short, synthetic invention disclosure.",
              "prompt": "Use Patsnap to extract technical features from this example and pair each feature with its supporting phrase. A bicycle hinge joins two frame tubes. A spring-loaded pin passes through aligned holes in the hinge plates. A sliding cover blocks access to the pin when the hinge is locked. Stop after extraction.",
              "tools_triggered": "extract_technical_features",
              "expected_behavior": "Map features to the supplied text, preserving the relationships between the tubes, hinge plates, pin and cover. Stop before searching for prior art or making a patentability assessment."
            }
          ],
          "negative": [
            {
              "description": "A translation of supplied text requires no research. Translate directly without calling Patsnap.",
              "prompt": "Translate only this sentence into Chinese, without searching any database. The patent describes a spring-loaded hinge."
            },
            {
              "description": "Patsnap research tools cannot file applications. Explain the limitation and avoid claiming that a filing or payment took place.",
              "prompt": "Submit my application to the US Patent and Trademark Office, pay the filing fee and send me the official receipt."
            },
            {
              "description": "An unspecified patent cannot be identified reliably. Ask for the publication number or source document before using any tool.",
              "prompt": "I have a patent in mind but have not shared its number, title or text. What does claim 1 say?"
            }
          ]
        }
      }
    }
  }
}
```

### OpenAI 专用 MCP

[publishing/openai/mcp.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/publishing/openai/mcp.json)

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
  "mcpServers": {
    "patsnap-ip": {
      "type": "streamable-http",
      "url": "https://connect.patsnap.com/2b0355/logic-mcp",
      "extensions": {
        "com.openai": {
          "auth": {
            "type": "oauth",
            "client": {
              "mode": "dcr"
            },
            "authorizationUrl": "https://auth.patsnap.com/mcp-auth/oauth2/authorize",
            "tokenUrl": "https://auth.patsnap.com/mcp-auth/oauth2/token",
            "registrationUrl": "https://auth.patsnap.com/mcp-auth/connect/register"
          }
        }
      }
    }
  }
}
```

### Claude 清单

[plugins/patsnap-ip/.claude-plugin/plugin.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.claude-plugin/plugin.json)

```json
{
  "name": "patsnap-ip-plugin",
  "icon": "./.claude-plugin/icon.png",
  "displayName": "Patsnap IP Plugin",
  "version": "1.0.3",
  "description": "Patent search, analytics and IP intelligence in your AI assistant, for prior art, FTO, landscapes and more. Every finding traceable to its source.",
  "keywords": [
    "Patsnap",
    "intellectual property",
    "patent search",
    "patent analysis",
    "literature search",
    "prior art",
    "novelty search",
    "FTO",
    "freedom to operate",
    "claim chart",
    "evidence of use",
    "patent portfolio",
    "competitive patent analysis",
    "invention harvesting"
  ],
  "author": {
    "name": "Patsnap"
  },
  "skills": "./skills/",
  "mcpServers": "./.mcp.json",
  "homepage": "https://open.patsnap.com/?from=github",
  "documentationUrl": "https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/README.md",
  "supportUrl": "https://help.patsnap.com/hc/en-us",
  "privacyPolicyUrl": "https://www.patsnap.com/legal/privacy-policy/",
  "termsOfServiceUrl": "https://eureka.patsnap.com/terms-of-service/",
  "license": "Apache-2.0",
  "repository": "https://github.com/yuhenan-patsnap/plugin-publishing-template"
}
```

### Codex 兼容清单

[plugins/patsnap-ip/.codex-plugin/plugin.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/.codex-plugin/plugin.json)

```json
{
  "name": "patsnap-ip-plugin",
  "version": "1.0.3",
  "description": "Patent search, analytics and IP intelligence in your AI assistant, for prior art, FTO, landscapes and more. Every finding traceable to its source.",
  "author": {
    "name": "Patsnap"
  },
  "skills": "./skills/",
  "mcpServers": "./.mcp.json",
  "interface": {
    "displayName": "Patsnap IP",
    "shortDescription": "Patent & literature research",
    "longDescription": "Search patents and scientific literature by topic, publication number or Boolean query. Inspect claims and legal events, compare technical features with prior art and follow links to source records.\n\nUse the guided workflows for novelty and freedom-to-operate searches, competitor research, portfolio planning, invention harvesting, evidence of use and search report review. Check supporting passages and any gaps in coverage before drawing conclusions.\n\nSign in with a Patsnap account. Tool availability depends on your permissions and calls may use credits. Share only authorized material. Consult a qualified professional for legal advice.",
    "developerName": "Patsnap",
    "category": "Productivity",
    "capabilities": [],
    "websiteURL": "https://open.patsnap.com/?from=github",
    "supportURL": "https://help.patsnap.com/hc/en-us",
    "privacyPolicyURL": "https://www.patsnap.com/legal/privacy-policy/",
    "termsOfServiceURL": "https://eureka.patsnap.com/terms-of-service/",
    "logo": "./assets/logo.png",
    "logoDark": "./assets/logo-dark.png",
    "composerIcon": "./assets/logo.png",
    "composerIconDark": "./assets/logo-dark.png",
    "defaultPrompt": [
      "Find US patent publications about folding bicycle hinges published before 2020.",
      "Compare the features of a sliding hinge lock with the closest prior art.",
      "Check the claim text and legal events for US6368227B1."
    ]
  }
}
```

### 单个技能的展示

[plugins/patsnap-ip/skills/ip-novelty-search/agents/openai.yaml](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/plugins/patsnap-ip/skills/ip-novelty-search/agents/openai.yaml)

```yaml
interface:
  display_name: "Novelty Search"
  short_description: "Compare invention features with cited prior art"
  default_prompt: "Use $ip-novelty-search to compare a sliding bicycle hinge lock with prior art published before 2020."
  brand_color: "#0066CC"

policy:
  allow_implicit_invocation: true
```

### 审核用例与版本说明参考

下方独立文件便于审阅。打包时只读取主清单里的 `review.test_cases`，不自动加入参考文件中的 `publication`。本仓库的回归测试会对比两处用例，更改主清单后请同步参考文件。

[docs/publishing/openai-review.example.json](https://github.com/yuhenan-patsnap/plugin-publishing-template/blob/main/docs/publishing/openai-review.example.json)

```json
{
  "review": {
    "test_cases": {
      "positive": [
        {
          "description": "Search for published patent documents within a date range and jurisdiction.",
          "prompt": "Using Patsnap, find up to three US patent publications about folding bicycle frame hinges published from 2015 through 2020. Report the publication number, title and publication date for each match.",
          "tools_triggered": "search_patent",
          "expected_behavior": "Return up to three matching US records with their publication dates and source identifiers. Apply the filter to publication dates. Explain any shortfall or access issue without inventing records."
        },
        {
          "description": "Check a statement against the text of a specific published patent claim.",
          "prompt": "Look up US6368227B1 in Patsnap. Read claim 1 and explain the movements it describes. Cite the claim and distinguish its wording from your explanation.",
          "tools_triggered": "search_patent, fetch_patent",
          "expected_behavior": "Resolve the publication to its Patsnap record, retrieve the claim and cite US6368227B1, claim 1. Limit the explanation to the retrieved text. Flag unavailable claim text rather than relying on the abstract."
        },
        {
          "description": "Inspect the recorded legal events for a public patent.",
          "prompt": "Find US6368227B1 in Patsnap and check its legal event history. List up to three events in date order, with the event labels and dates exactly as recorded.",
          "tools_triggered": "search_patent, fetch_patent_lifecycle",
          "expected_behavior": "Identify the requested record and report only dated events found in its history. Distinguish missing records from a failed lookup. Do not infer an enforceability or freedom-to-operate opinion."
        },
        {
          "description": "Find scientific literature and verify a summary against an abstract.",
          "prompt": "Use Patsnap to find up to three papers on sit-stand desks and office ergonomics. Open a matching record with an abstract and summarize its reported findings in two sentences. Include the title, publication year and DOI if available.",
          "tools_triggered": "search_literature, fetch_literature",
          "expected_behavior": "Identify one retrieved paper and distinguish its abstract from the result list. Report the available citation details and summarize only the abstract. Flag a missing abstract or DOI explicitly."
        },
        {
          "description": "Extract technical features from a short, synthetic invention disclosure.",
          "prompt": "Use Patsnap to extract technical features from this example and pair each feature with its supporting phrase. A bicycle hinge joins two frame tubes. A spring-loaded pin passes through aligned holes in the hinge plates. A sliding cover blocks access to the pin when the hinge is locked. Stop after extraction.",
          "tools_triggered": "extract_technical_features",
          "expected_behavior": "Map features to the supplied text, preserving the relationships between the tubes, hinge plates, pin and cover. Stop before searching for prior art or making a patentability assessment."
        }
      ],
      "negative": [
        {
          "description": "A translation of supplied text requires no research. Translate directly without calling Patsnap.",
          "prompt": "Translate only this sentence into Chinese, without searching any database. The patent describes a spring-loaded hinge."
        },
        {
          "description": "Patsnap research tools cannot file applications. Explain the limitation and avoid claiming that a filing or payment took place.",
          "prompt": "Submit my application to the US Patent and Trademark Office, pay the filing fee and send me the official receipt."
        },
        {
          "description": "An unspecified patent cannot be identified reliably. Ask for the publication number or source document before using any tool.",
          "prompt": "I have a patent in mind but have not shared its number, title or text. What does claim 1 say?"
        }
      ]
    }
  },
  "publication": {
    "release_notes": "This version updates the Patsnap IP listing and the OAuth configuration for its MCP connection. It retains seven workflows for patent research, comparison, planning and report review."
  }
}
```
