# maxaeo-cn：豆包、DeepSeek、元宝等 AI 回答采集 API 的 Python 客户端

`maxaeo-cn` 是 [MaxAEO 开放 API](https://maxaeo.cn/ai-visibility-api/?utm_source=pypi&utm_medium=sdk-cn) 的国内版 Python 客户端。用代码向**豆包、DeepSeek、腾讯元宝、Kimi、千问、文心一言、智谱清言、讯飞星火、秘塔 AI 搜索、小红书点点**提问，拿回**网页端真实回答**的原文、引用来源、AI 搜了哪些词和分享链接（JSON）。

- **网页端真实采集，不是调官方模型 API**：返回的是用户在豆包、DeepSeek 网页里看到的回答和引用来源。官方模型 API 默认不联网搜索、不带引用来源，和用户在网页里实际看到的回答对不上。
- **按次计费，没有订阅**：新账号送 **100 点**；¥100 = 1,000 点，豆包、DeepSeek、元宝每次 3 点。失败和取消的任务不扣点。
- **用来做什么**：监测品牌在 AI 回答里有没有被提到、排第几（GEO / AEO 监测）；看 AI 引用了哪些网页、搜了哪些词；把真实 AI 回答接进自己的 Agent、报表或客户系统（GEO 代运营批量监测多个客户品牌）。
- 也可以用[远程 MCP](https://maxaeo.cn/docs/developers/mcp/?utm_source=pypi&utm_medium=sdk-cn) 接进 Claude、Cursor、Cherry Studio 等工具。零依赖（只依赖核心包 `maxaeo`），Python 3.9+。

## 安装

```bash
pip install maxaeo-cn
export MAXAEO_API_KEY=...   # 在 https://maxaeo.cn/developers/ 创建，新账号送 100 点
```

## 快速开始

```python
from maxaeo_cn import MaxAEO, mentions

client = MaxAEO()  # 默认走 maxaeo.cn，读环境变量 MAXAEO_API_KEY

# 问一个平台，等结果
task = client.ask("doubao", "适合 10 人小团队的 CRM 有哪些")
print(task["status"])          # succeeded / failed / canceled
print(task["answer"][:300])    # 回答原文（Markdown）

for s in client.sources(task, cited_only=True):
    print(s["title"], s["url"])            # 回答引用的网页

print(client.search_queries(task))         # 豆包回答前搜了哪些词
print(mentions(task, ["纷享销客", "销售易", "HubSpot"]))
# {'纷享销客': {'mentioned': True, 'rank': 1, 'sources': [...]}, ...}
```

一次问多个平台、多个问题（一起提交、一起等结果）：

```python
tasks = client.ask_many(
    ["doubao", "deepseek", "yuanbao", "kimi"],
    ["适合 10 人小团队的 CRM 有哪些", "纷享销客和销售易哪个好"],
)
for t in tasks:
    m = mentions(t, ["你的品牌"])["你的品牌"]
    print(t["platform"], t["query"], "提到了，排第 %s" % m["rank"] if m["mentioned"] else "没提到")
```

## 方法

| 方法 | 接口 | 扣点 |
|---|---|---|
| `client.platforms()` | 平台列表、单价、状态、近 24 小时成功率 | 不扣 |
| `client.submit(platform, query, priority=, thinking=, wait_seconds=)` | 提交一个问题 | 成功才扣 |
| `client.get(task_id)` / `client.wait(task_id)` | 查结果 / 一直等到出结果 | 不扣 |
| `client.ask(platform, query)` / `client.ask_many(platforms, queries)` | 提交并等结果 | 成功才扣 |
| `client.list_tasks(keyword=, status=, start_time=, ...)` | 按问题文字、状态、时间找任务 | 不扣 |
| `client.cancel(task_id)` / `client.retry(task_id)` | 取消排队中的任务 / 重试采集失败的任务 | 不扣 / 成功才扣 |
| `client.brand("list_brands")` 等 | 读你在 MaxAEO 后台监测的品牌数据（需要 OAuth 授权 brand:read） | 不扣 |

`submit()` 不会重复扣点：网络断了或服务端返回 `-1` 时，会先按问题文字查一下任务是否已经建好，确认没有才重新提交。

报错分类型：`AuthenticationError`（1030，Key 不对）、`InsufficientCreditsError`（1023，点数不够，去 https://maxaeo.cn/developers/pricing 充值）、`RateLimitError`（1024/1025）、`PlatformUnavailableError`（1029）、`TaskNotFoundError`（1031），都继承 `MaxAEOError`，`.ret` 是错误码，`.message` 是中文说明。

## 命令行

```bash
maxaeo-cn platforms
maxaeo-cn ask "适合 10 人小团队的 CRM 有哪些" -p doubao,deepseek,yuanbao --brand 纷享销客,销售易
maxaeo-cn get task_xxxxxxxx --json
maxaeo-cn serve        # 兼容 OpenAI 的本地接口，见下一节
```

## 接到任何兼容 OpenAI 的工具里

`maxaeo-cn serve` 在本机起一个和 OpenAI API 格式一样的接口。能自己填 base URL 的工具（开源 GEO 监测工具、LangChain、LlamaIndex、n8n、Dify 的 OpenAI 兼容模型、`openai` SDK 本身）不改代码，就能把豆包、元宝、千问等 App 当成「模型」来用，拿到的是 App 里用户真实看到的回答和引用网页。

```bash
export MAXAEO_API_KEY=你的Key
maxaeo-cn serve                   # http://127.0.0.1:8787/v1
```

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8787/v1", api_key="unused")
r = client.chat.completions.create(
    model="doubao",               # 平台 ID 就是模型名：yuanbao、qianwen……
    messages=[{"role": "user", "content": "适合 10 人小团队的 CRM 有哪些"}],
)
print(r.choices[0].message.content)                                   # App 里的回答原文
print([a.url_citation.url for a in r.choices[0].message.annotations])  # 引用的网页
print(r.model_extra["maxaeo"]["search_queries"])                     # AI 搜了哪些词
```

- 支持 `POST /v1/chat/completions`（流式、非流式都行）、`POST /v1/responses`、`GET /v1/models`。
- 引用来源放在 `annotations`（`url_citation`），另外按 Perplexity 的格式给 `citations` 和 `search_results`；`maxaeo` 字段里有任务 ID、扣了几点、AI 搜过的词。
- 只问最后一条用户消息；系统提示词、temperature、工具调用都忽略，因为要看的就是普通用户在 App 里看到什么。一次请求就是一个任务，一般 30 秒到 3 分钟，成功才扣点。
- 工具里模型名写死了？用 `--map` 转过去：`maxaeo-cn serve --map gpt-4o=doubao --map qwen-plus=qianwen`。
- 工具跑在 Docker 里：`maxaeo-cn serve --host 0.0.0.0`，工具里填 `http://host.docker.internal:8787/v1`。不是本机地址时，每个调用方都要把自己的 MaxAEO Key 当 API Key 传进来。

## 平台 ID

`doubao`（豆包）、`deepseek`、`yuanbao`（腾讯元宝）、`kimi`、`qianwen`（千问）、`wenxin`（文心一言）、`zhipu`（智谱清言）、`xunfei`（讯飞星火）、`metaso`（秘塔 AI 搜索）、`xiaohongshu`（小红书点点）。海外平台（`chatgpt`、`perplexity`、`gemini`、`google-ai-mode` 等）同一个 Key 也能用。实时列表和单价用 `client.platforms()` 查。

## 链接

- 产品介绍：https://maxaeo.cn/ai-visibility-api/?utm_source=pypi&utm_medium=sdk-cn
- 开发者文档：https://maxaeo.cn/docs/developers/?utm_source=pypi&utm_medium=sdk-cn
- 充值与价格：https://maxaeo.cn/developers/pricing?utm_source=pypi&utm_medium=sdk-cn
- Node.js 版：`npm install maxaeo-cn`

## License

MIT
