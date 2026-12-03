# Cursor、Cline、Continue、Cherry Studio 接入 HZAPI（HZ AI）配置速查

> 核对日期：2026-12-03。字段名分别核对自：Cline 官方文档（OpenAI Compatible / Anthropic 页）、Continue 官方文档（config.yaml reference 与 OpenAI / Anthropic provider 页）、Cherry Studio 官方文档仓库（模型服务设置、自定义服务商）。Cursor 的 BYOK 说明见文末「未能核实」。地址规范以 HZ AI 官方手册 <https://hziai.cc/guide/> 第 02 节为准。

## 先记住地址规则

| 客户端 | 地址 | 备注 |
|---|---|---|
| Cline（Anthropic 协议 / Claude） | `https://api.hzapi.vip` | **不带 `/v1`**（HZ 手册把 Cline、Roo Code、Claude Code 列在同一行） |
| Cline（OpenAI Compatible） | `https://api.hzapi.vip/v1` | 带 `/v1` |
| Cursor / Cherry Studio | `https://api.hzapi.vip/v1` | 带 `/v1`（HZ 手册） |
| Continue（`provider: openai`） | `https://api.hzapi.vip/v1` | 带 `/v1` |
| Continue（`provider: anthropic`） | `https://api.hzapi.vip` | 不带 `/v1` |

通用原则：**会自己拼 `/v1/messages` 的 Anthropic 类配置用根地址；OpenAI 兼容配置用 `/v1`**。先 `GET https://api.hzapi.vip/v1/models`（`Authorization: Bearer sk-xxxx`）确认密钥和分组，再去配客户端。一把密钥只绑定一个分组，客户端里能选的模型取决于这把密钥。

---

## 1. Cline（VS Code 扩展）

Cline 设置面板（⚙️）里有两种可用方式。

**方式 A：Anthropic 协议（HZ 手册推荐，用于 Claude 模型）**

1. API Provider 选 **Anthropic**。
2. 填 API Key：`sk-xxxx`。
3. 勾选 **Use custom base URL**，填 `https://api.hzapi.vip`（不带 `/v1`）。
4. 选择或填写模型，如 `claude-fable-5-2`（以 `/v1/models` 为准）。

**方式 B：OpenAI Compatible**

1. API Provider 选 **OpenAI Compatible**。
2. Base URL：`https://api.hzapi.vip/v1`；API Key：`sk-xxxx`；Model ID：如 `deepseek-v4-pro`。
3. 展开 *Model Configuration*，按模型实际能力设置 Max Output Tokens、Context Window、是否支持图片。
4. 点 **Verify** 验证连接（Cline 文档里的验证按钮）。

Cline 排障：`Invalid API Key`→重新复制；`Model Not Found`→模型 ID 与分组不匹配；连接错误→检查 Base URL 和本机网络。

---

## 2. Continue（VS Code / JetBrains）

在 Continue 的 `config.yaml`（通常在 `~/.continue/config.yaml`，也可从 Continue 面板的配置入口打开）里加模型：

```yaml
name: HZAPI
version: 1.0.0
schema: v1
models:
  # OpenAI 兼容：Chat Completions
  - name: HZAPI deepseek-v4-pro
    provider: openai
    model: deepseek-v4-pro
    apiBase: https://api.hzapi.vip/v1
    apiKey: sk-xxxx            # 或使用 Continue 的 secrets 写法：${{ secrets.HZAPI_API_KEY }}
    roles:
      - chat
      - edit
      - apply

  # Anthropic 协议：根地址，不带 /v1
  - name: HZAPI claude-fable-5-2
    provider: anthropic
    model: claude-fable-5-2
    apiBase: https://api.hzapi.vip
    apiKey: sk-xxxx
    roles:
      - chat
      - edit
```

要点（均来自 Continue 官方文档）：

- 用 OpenAI 兼容服务时，`provider: openai` 加上 `apiBase` 即可；`apiKey` 作为 Bearer 头发送。
- 默认情况下，Continue 对 o 系列和 gpt-5 系模型会走 `/responses`。如果你的分组/模型不支持，会报错，可对该模型加 `useResponsesApi: false` 强制走 `/chat/completions`。
- 一把密钥只绑一个分组，所以 `openai` 与 `anthropic` 两条配置如果来自不同分组，要用各自的令牌。
- 想把密钥放在配置文件外：Continue 支持 `${{ secrets.NAME }}` 写法，具体存放位置请按 Continue 官方 secrets 文档操作。

---

## 3. Cherry Studio（桌面客户端）

1. **设置 → 模型服务**，点列表下方的 **+ 添加服务商**，打开「添加自定义提供商」。
2. 填：
   - **提供商名称**：`HZAPI`
   - **API 密钥**：`sk-xxxx`（Cherry Studio 支持多个密钥用英文逗号分隔轮询，一个就够了）
   - **端点设置**：默认可加 **OpenAI** 与 **Anthropic** 两种端点；在「更多设置」里还能加 **OpenAI Responses** 等。
     - OpenAI 端点：`https://api.hzapi.vip/v1`（HZ 手册写法）
     - Anthropic 端点：`https://api.hzapi.vip`（不带 `/v1`）
     - OpenAI Responses 端点（如需要）：同样用 `https://api.hzapi.vip/v1`
3. 点「添加」保存后进入该服务商页，点 **获取模型列表**，在弹出的「模型管理」里点 `+` 把要用的模型加进来（也可以手动添加模型 ID）。注意：**只有加入列表的模型才会出现在模型选择器里**。
4. 点 **检测**，选一个对话模型测试连通。
5. **务必打开服务商右上角的启用开关**，否则模型不会出现在选择列表里。

关于 `/v1` 的自动拼接：Cherry Studio 官方文档说明，通常只填根地址，它会自动补 `/v1/chat/completions` 之类；如果请求路径不规范，可填完整地址并以 `#` 结尾，结尾是 `#` 时不再拼接任何版本路径。HZ AI 的地址规则是 OpenAI 兼容填 `/v1`、Anthropic 填根地址，建议你按上表填写后，对照输入框下方显示的请求路径预览（如有）确认没有出现 `/v1/v1`。**不要**在地址里写 `/chat/completions`。

---

## 4. Cursor

Cursor 的自带 API Key 入口（设置 → Models → API Keys）有 *OpenAI API Key* 开关和 *Override OpenAI Base URL* 开关。按 HZ 手册，Cursor 填 `https://api.hzapi.vip/v1`：

1. Cursor 设置（macOS `Cmd+Shift+J`，Windows/Linux `Ctrl+Shift+J`）→ **Models** → 展开 **API Keys**。
2. 在 OpenAI API Key 输入 `sk-xxxx` 并打开 *Use OpenAI API Key*。
3. 打开 **Override OpenAI Base URL**，填 `https://api.hzapi.vip/v1`。
4. 在模型列表里添加你要用的模型 ID（与 `/v1/models` 完全一致），然后在聊天/Agent 里选择。

使用前请知道（来自第三方文档与 Cursor 论坛里工作人员的说明，**Cursor 官方文档页未能核实**，见文末）：

- 这个覆盖是**全局**的：打开期间，OpenAI 系请求都会走这个地址，包括 Cursor 自带的 GPT 模型。切回 Cursor 自家模型前要关掉它。
- 只作用于 Chat / Agent，不作用于 Tab 补全。
- 请求是从 Cursor 服务器发出的，所以地址必须公网可达（`api.hzapi.vip` 满足）。
- 有第三方文档称：以 `claude-` 开头的模型名不会走这个 OpenAI 覆盖。若你主要想在编辑器里用 Claude，优先考虑 Cline 或 Continue 的 Anthropic 配置。

---

## 通用排障表

| 现象 | 常见原因 | 处理 |
|---|---|---|
| `404` | `/v1` 填错：Anthropic 类多写了 `/v1`，或 OpenAI 类漏了 `/v1`；地址里带了 `/chat/completions` | 按上面的地址表改；官方手册称超过 90% 的首次 404 都是这个原因 |
| `401` | 密钥不完整、带空格、用了 Studio 站密钥 | 重新复制；密钥必须来自 hziai.cc 控制台 |
| `model_not_found` | 模型 ID 拼错或不在这把密钥的分组内 | `GET /v1/models` 核对，或换对应分组的令牌 |
| `403` | 余额/子令牌额度到顶 | 控制台「钱包」/「令牌管理」 |
| `410` | 还在用已退役域名 `zlapi.hzapi.vip` | 换成 `https://api.hzapi.vip` |
| `429` | 并发突发触发分组流控 | 降低并发、退避重试 |
| 超时、`502`/`504` | 深度思考首字前较久；本地代理 60 秒切断 | 开启流式，客户端超时调到 180s 以上 |
| 模型列表里没有想要的模型 | 没点「获取模型列表」或没加入列表；服务商启用开关没开（Cherry Studio）；令牌分组里没有该模型 | 按上面各步骤检查 |

## 未能核实

- Cursor 官方文档页（`cursor.com/docs/settings/api-keys`）当前内容只介绍了 OpenAI、Anthropic、Google、Azure、AWS Bedrock 的自带密钥入口，**没有写 Override OpenAI Base URL 的字段**；上面 Cursor 的步骤来自多份第三方集成文档和 Cursor 论坛里工作人员的回复。Cursor 版本不同，界面可能有差异。
- Continue 的 `~/.continue/config.yaml` 具体路径、`secrets` 的存放位置，本文没有从官方页面逐字核对。
- Cherry Studio 在 `/v1` 已存在时是否保持不变，官方文档页没有明说，只有第三方文章提到。

## 参考

- HZ AI 接入手册：<https://hziai.cc/guide/>
- Cline：`https://docs.cline.bot/provider-config/openai-compatible`、`.../anthropic`
- Continue：`https://docs.continue.dev/reference`、`https://docs.continue.dev/customize/model-providers/top-level/openai`
- Cherry Studio 文档仓库：`CherryHQ/cherry-studio-website`（`pre-basic/settings/providers.md`、`pre-basic/providers/zi-ding-yi-fu-wu-shang.md`）
