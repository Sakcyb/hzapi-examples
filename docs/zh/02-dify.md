# 在 Dify 里把 HZAPI（HZ AI）配成自定义 OpenAI 兼容供应商

> 适用：Dify（通过官方插件 **OpenAI-API-compatible**）。核对日期：2026-12-03。字段名取自 Dify 官方插件仓库 `langgenius/dify-official-plugins` 中 `models/openai_api_compatible`（manifest 0.0.87）的供应商定义，以及 HZ AI 官方手册 <https://hziai.cc/guide/>（第 09 节点名 Dify / FastGPT / LangChain 走 Chat Completions）。不同 Dify 版本里个别标签的措辞可能略有差异，以你界面为准。

## 一句话结论

Dify 里 **API Base URL 填 `https://api.hzapi.vip/v1`（带 `/v1`）**，不要加 `/chat/completions`；模型名必须与 `GET /v1/models` 返回的 ID 完全一致。

## 0. 准备

- 在 <https://hziai.cc/> 控制台为目标模型所在的分组新建令牌（**一把密钥绑定一个分组**），得到 `sk-xxxx`。
- 先用 curl 确认密钥和分组没问题（零消耗）：

```bash
curl -sS https://api.hzapi.vip/v1/models -H "Authorization: Bearer $HZAPI_API_KEY"
```

记下想用的模型 ID。HZ 手册里的 Chat Completions 示例用的是 `deepseek-v4-pro`，具体以你令牌所属分组返回的列表和 [模型广场](https://hziai.cc/model-plaza/) 为准。

## 1. 安装插件

1. 进入 Dify，右上角头像 → **设置（Settings）** → **模型供应商（Model Provider）**。
2. 在插件市场里搜索并安装 **OpenAI-API-compatible**（作者 langgenius）。

## 2. 添加模型

在该供应商卡片上点 **添加模型（Add Model）**，按下表填写：

| Dify 里的字段 | 填什么 | 说明 |
|---|---|---|
| Model Type | LLM | |
| Model Name（模型名称） | `deepseek-v4-pro`（示例） | 必须是 `/v1/models` 里真实存在的 ID，区分大小写 |
| Model display name（模型显示名称） | 随意，如 `HZAPI deepseek-v4-pro` | 仅用于界面显示，可选 |
| API Key | `sk-xxxx` | 你的分组令牌 |
| API Base URL（旧版叫 API endpoint URL） | `https://api.hzapi.vip/v1` | **带 `/v1`**，不要带 `/chat/completions` |
| API endpoint 中的模型名称 | 留空（或与 Model Name 相同） | 只有 Dify 里的名字想和网关里的名字不同时才填 |
| Completion mode（对话类型） | Chat（对话） | |
| Model context size（上下文长度） | 按该模型实际上下文填 | 默认 4096，偏小，请按模型实际能力调整 |
| Upper bound for max tokens（最大 token 上限） | 按需 | 默认 4096 |
| Vision Support（视觉支持） | 按模型能力选 | 不确定就先选「不支持」 |
| API Type（若你的版本有这一项） | Chat Completions API（`/chat/completions`） | 调用 `gpt-6.2-astra` 等 Responses 栈模型时可改选 Responses API（`/responses`），HZ 手册推荐这类模型走 `/v1/responses` |

保存后，在工作流/聊天助手里选这个模型即可。每个模型都要单独添加一次；要用多个分组的模型，就为每个分组建一把令牌、各添加一次。

## 3. 在应用里验证

新建一个聊天助手，选刚加的模型，发一句话。如果 Dify 里只想看底层请求是否通，对照上面的 curl：

```bash
curl -sS https://api.hzapi.vip/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $HZAPI_API_KEY" \
  -d '{"model":"deepseek-v4-pro","messages":[{"role":"user","content":"ping"}]}'
```

curl 通、Dify 不通，说明问题在 Dify 里的字段；curl 也不通，问题在密钥/分组/模型名。

## 常见报错与排查

| 现象 | 常见原因 | 处理 |
|---|---|---|
| 保存时报凭据校验失败 / 连接失败 | URL、Key 或模型名有一项不对 | 先用上面的 curl 单独验证；再逐项核对 Dify 字段 |
| `404 Not Found` | Base URL 漏了 `/v1`，或多写了 `/chat/completions` / 重复 `/v1`（如 `/v1/v1/...`） | 改成 `https://api.hzapi.vip/v1`。注意：**Claude Code 用不带 `/v1` 的根地址，Dify 的 OpenAI 兼容供应商要带 `/v1`**，别混用 |
| `401 Unauthorized` | 密钥没复制全、混入空格或换行，或用了 Studio 站的密钥 | 重新复制；确认来自 hziai.cc 控制台 |
| `model_not_found` | Model Name 拼写不对，或不在这把令牌的分组里 | `GET /v1/models` 核对；或为对应分组新建令牌 |
| `403` | 余额耗尽或子令牌额度到顶 | 控制台「钱包」/「令牌管理」调整 |
| `429` | 并发突发触发分组流控 | 降低并行度，工作流里加重试与退避 |
| 长文本/深度思考超时、`502`/`504` | 首字前推演较久，或前置代理 60 秒切断 | 优先用流式；调大 Dify 与反向代理的超时（HZ 官方建议客户端超时 180s 以上） |
| 请求超出上下文报错 | 「上下文长度」填得比模型实际更大 | 按模型真实上限填写 |
| 带图片的节点报错 | 选了「支持视觉」但模型不支持 | 去掉 Vision Support，或换用支持图片的模型（以模型广场为准） |

## 参考

- HZ AI 接入手册：<https://hziai.cc/guide/>
- Dify 插件仓库：`https://github.com/langgenius/dify-official-plugins/tree/main/models/openai_api_compatible`
