# maxaeo-cn：豆包、DeepSeek、元宝等 AI 回答采集 API 的 Node.js 客户端

`maxaeo-cn` 是 [MaxAEO 开放 API](https://maxaeo.cn/ai-visibility-api/?utm_source=npm&utm_medium=sdk-cn) 的国内版 Node.js / TypeScript 客户端。用代码向**豆包、DeepSeek、腾讯元宝、Kimi、千问、文心一言、智谱清言、讯飞星火、秘塔 AI 搜索、小红书点点**提问，拿回**网页端真实回答**的原文、引用来源、AI 搜了哪些词和分享链接（JSON）。

- **网页端真实采集，不是调官方模型 API**：返回的是用户在豆包、DeepSeek 网页里看到的回答和引用来源。官方模型 API 默认不联网搜索、不带引用来源，和用户在网页里实际看到的回答对不上。
- **按次计费，没有订阅**：新账号送 **100 点**；¥100 = 1,000 点，豆包、DeepSeek、元宝每次 3 点。失败和取消的任务不扣点。
- **用来做什么**：监测品牌在 AI 回答里有没有被提到、排第几（GEO / AEO 监测）；看 AI 引用了哪些网页、搜了哪些词；把真实 AI 回答接进自己的 Agent、报表或客户系统（GEO 代运营批量监测多个客户品牌）。
- 也可以用[远程 MCP](https://maxaeo.cn/docs/developers/mcp/?utm_source=npm&utm_medium=sdk-cn) 接进 Claude、Cursor、Cherry Studio 等工具。只依赖核心包 `maxaeo`，Node 18.17+，ESM，自带类型。

## 安装

```bash
npm install maxaeo-cn
export MAXAEO_API_KEY=...   # 在 https://maxaeo.cn/developers/ 创建，新账号送 100 点
```

## 快速开始

```js
import { MaxAEO, mentions } from "maxaeo-cn";

const client = new MaxAEO(); // 默认走 maxaeo.cn，读环境变量 MAXAEO_API_KEY

// 问一个平台，等结果
const task = await client.ask("doubao", "适合 10 人小团队的 CRM 有哪些");
console.log(task.status);               // succeeded / failed / canceled
console.log(task.answer.slice(0, 300)); // 回答原文（Markdown）

for (const s of MaxAEO.sources(task, { citedOnly: true })) console.log(s.title, s.url); // 回答引用的网页
console.log(MaxAEO.searchQueries(task)); // 豆包回答前搜了哪些词
console.log(mentions(task, ["纷享销客", "销售易", "HubSpot"]));
// { 纷享销客: { mentioned: true, rank: 1, sources: [...] }, ... }
```

一次问多个平台、多个问题（一起提交、一起等结果）：

```js
const tasks = await client.askMany(
  ["doubao", "deepseek", "yuanbao", "kimi"],
  ["适合 10 人小团队的 CRM 有哪些", "纷享销客和销售易哪个好"],
);
for (const t of tasks) {
  const m = mentions(t, ["你的品牌"])["你的品牌"];
  console.log(t.platform, t.query, m.mentioned ? `提到了，排第 ${m.rank}` : "没提到");
}
```

## 方法

| 方法 | 接口 | 扣点 |
|---|---|---|
| `client.platforms()` | 平台列表、单价、状态、近 24 小时成功率 | 不扣 |
| `client.submit(platform, query, { priority, thinking, waitSeconds })` | 提交一个问题 | 成功才扣 |
| `client.get(taskId)` / `client.wait(taskId)` | 查结果 / 一直等到出结果 | 不扣 |
| `client.ask(platform, query)` / `client.askMany(platforms, queries)` | 提交并等结果 | 成功才扣 |
| `client.listTasks({ keyword, status, start_time })` | 按问题文字、状态、时间找任务 | 不扣 |
| `client.cancel(taskId)` / `client.retry(taskId)` | 取消排队中的任务 / 重试采集失败的任务 | 不扣 / 成功才扣 |
| `client.brand("list_brands")` 等 | 读你在 MaxAEO 后台监测的品牌数据（需要 OAuth 授权 brand:read） | 不扣 |

`submit()` 不会重复扣点：网络断了或服务端返回 `-1` 时，会先按问题文字查一下任务是否已经建好，确认没有才重新提交。

报错分类型：`AuthenticationError`（1030，Key 不对）、`InsufficientCreditsError`（1023，点数不够，去 https://maxaeo.cn/developers/pricing 充值）、`RateLimitError`（1024/1025）、`PlatformUnavailableError`（1029）、`TaskNotFoundError`（1031），都继承 `MaxAEOError`，`.ret` 是错误码，`.messageZh` 是中文说明。

## 命令行

```bash
npx maxaeo-cn platforms
npx maxaeo-cn ask "适合 10 人小团队的 CRM 有哪些" -p doubao,deepseek,yuanbao --brand 纷享销客,销售易
npx maxaeo-cn get task_xxxxxxxx --json
```

## 平台 ID

`doubao`（豆包）、`deepseek`、`yuanbao`（腾讯元宝）、`kimi`、`qianwen`（千问）、`wenxin`（文心一言）、`zhipu`（智谱清言）、`xunfei`（讯飞星火）、`metaso`（秘塔 AI 搜索）、`xiaohongshu`（小红书点点）。海外平台（`chatgpt`、`perplexity`、`gemini`、`google-ai-mode` 等）同一个 Key 也能用。实时列表和单价用 `client.platforms()` 查。

## 链接

- 产品介绍：https://maxaeo.cn/ai-visibility-api/?utm_source=npm&utm_medium=sdk-cn
- 开发者文档：https://maxaeo.cn/docs/developers/?utm_source=npm&utm_medium=sdk-cn
- 充值与价格：https://maxaeo.cn/developers/pricing?utm_source=npm&utm_medium=sdk-cn
- Python 版：`pip install maxaeo-cn`

## License

MIT
