# Render 自用版同步说明

本目录以本次提供的 `aistudio-api-master` 为上游基底，并保留 `geminiYiTiJi-main` 的 Render 定制功能。

## 保留的自用功能

- Render Secret Files / 环境变量导入多组 AI Studio Cookie（最多编号 1–10）。
- Google 官方 Gemini API Key 从环境变量或 Secret Files 读取，并按请求尝试轮换；失败后继续尝试下一枚 Key。
- OpenAI Chat Completions 兼容接口：`POST /v1/chat/completions`。
- SillyTavern 模型列表按来源加前缀：`pg-` 表示 Cookie 账号，`ais-` 表示官方 API Key。两种渠道不交叉回退。
- 只展示 Gemini 3.1–4.0 范围内、支持 `generateContent` 的聊天模型。
- Render Blueprint 与 `/health` 健康检查配置。

## 本次适配的上游结构变化

- 使用上游新版应用生命周期、后台任务、中间件、账号管理、请求日志和 Web 管理前端。
- 旧版 `infrastructure.account.cookie_parser` 已被上游拆分；OpenAI 路由现改为从 `credential_cache` 读取账号 Cookie，并继续使用新版 `cookie_codec` / `model_discovery`。
- Render 注入的 Cookie 在账号存储与轮循服务初始化前导入，确保新版账号轮循器能够直接管理它们。
- OpenAI 路由注册在 Gemini `/v1/models` 路由之前，使 `/v1/models` 返回 SillyTavern 所需的 OpenAI 模型列表格式；Gemini 原生模型列表仍可通过 `/v1beta/models` 访问。

## Render 配置

继续使用仓库中的 `render.yaml` 和 `.env.render.example`。官方 API Key Secret File 使用 `GOOGLE_API_KEYS_FILE`，Cookie Secret Files 使用 `AISTUDIO_COOKIE1_FILE`、`AISTUDIO_COOKIE2_FILE` 等环境变量。不要把真实 Cookie 或 API Key 提交到 Git。

## 更新提醒

更新代码不会自动迁移或覆盖 Render 上已有 Secret Files。部署前请保留原有环境变量与 Secret Files；不要删除 `AISTUDIO_WEB_PASSWORD`、Cookie 文件路径变量或 `GOOGLE_API_KEYS_FILE`。

## 旧版自定义解析兼容

- 保留旧版对 `[:thought ... :]`、`[_thought ... ]_`、`⌊thought ... ⌋`、`<thought>...</thought>`、`【_thought ... _】` 等内联思考标记的识别。
- 非流式响应会将标记内容归入 thinking；流式响应会缓冲开头的文本片段，因此标记跨多个传输数据块时也可正常分离。
- `AISTUDIO_COOKIE_NAME` 现在用于旧式单 Cookie 环境变量导入时设置账号显示名称；重复 Cookie 名称保留首次出现的值。

## 更新包说明

本 ZIP 是完整合并后的项目源码，不是只包含少数文件的增量补丁。更新时以本包中的完整源码为准；Render 控制台中的 Environment Variables 与 Secret Files 属于部署配置，不在 ZIP 内，也不会因替换源码而被主动删除。部署前仍建议记录现有变量名和 Secret File 路径。
