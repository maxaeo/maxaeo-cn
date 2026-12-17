# maxaeo-cn：豆包（网页 / App）、DeepSeek、元宝等 AI 回答采集 API 的 Node.js 客户端

`maxaeo-cn` 是 [MaxAEO 开放 API](https://maxaeo.cn/ai-visibility-api/?utm_source=npm&utm_medium=sdk-cn) 的国内版 Node.js / TypeScript 客户端。用代码向**豆包、腾讯元宝、千问（网页和 App）、DeepSeek、Kimi、文心一言、智谱清言、讯飞星火、秘塔 AI 搜索、小红书点点**提问，拿回**网页端、App 里的真实回答**原文、引用来源、AI 搜了哪些词、分享链接，以及豆包 App 回答里的商品卡（JSON）。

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
// { 纷享销客: { mentioned: true, rank: 1, sources: [...], cards: [] }, ... }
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

## 豆包 App、元宝 App、千问 App：拿商品卡

平台 ID `doubao_app`（豆包 App）、`yuanbao_app`（元宝 App）、`qianwen_app`（千问 App）是在手机上的 App 里真实提问，P2 都是每次 5 点。问购物类问题时，回答里常带商品卡（价格、店铺、购买链接），三个 App 的取法一样，把平台 ID 换掉就行：

```js
const task = await client.ask("doubao_app", "300元以内的机械键盘推荐");
for (const p of MaxAEO.products(task)) console.log(p.position, p.title, p.price, p.shop, p.url);
console.log(MaxAEO.answerText(task, { cards: "inline" })); // 卡片位写成「[商品：狼途LT84 ¥94 券后价]」
```

- `MaxAEO.mediaCards(task, { type })`：回答里的全部卡片，`type` 可选 `product` / `video` / `image` / `ranking` / `other`。每张卡有 `anchor`（正文里的占位符原文，如 `[](@replace=doubao_app_1)`，表示卡片插在这）和 `items`（title、url、imageUrl、source、author、duration、price、rating、publishTime、description，有啥给啥）。
- `MaxAEO.products(task)`：商品卡拍平成数组，每项 `title`、`price`、`shop`（店铺名）、`url`、`image_url`、`description`、`anchor`、`position`。**`position` 是这张卡的占位符在正文里排第几个卡片位（从 1 起，所有类型的卡片一起数）**，正文里找不到占位符时为 `null`。
- `MaxAEO.answerText(task, { cards: "strip" })`：正文。`strip`（默认）去掉占位符；`keep` 原样；`inline` 换成可读文字（商品 `[商品：名称 ¥价格]`，其他 `[视频：标题]`、`[图片]` 等）。`task.answer` 仍是原文。
- `mentions()` 会把商品卡标题和店铺名也算进去：多一个字段 `cards`（含这个名字的商品卡标题）；只出现在商品卡里的品牌也算「提到」，排名按卡片插在正文里的位置算。只想看正文传 `{ includeCards: false }`，结果和以前一样。
- 引用来源看平台和问题：元宝 App 的来源在 `sources()` 里，正文用 `[citation:3]` 这样的角标对应；千问 App 的购物类回答以商品卡为主，`sources()` 一般为空；豆包 App 有时也会为空。这都是正常的。`image_url` 可能带签名，过一段时间会失效，要长期留存请自己下载。

## 命令行

```bash
npx maxaeo-cn platforms
npx maxaeo-cn ask "适合 10 人小团队的 CRM 有哪些" -p doubao,deepseek,yuanbao --brand 纷享销客,销售易
npx maxaeo-cn ask "300元以内的机械键盘推荐" -p doubao_app   # 会列出商品卡，正文里的卡片位写成可读文字
npx maxaeo-cn get task_xxxxxxxx --json
```

## 平台 ID

`doubao`（豆包网页）、`doubao_app`（豆包 App，P2 每次 5 点）、`yuanbao_app`（元宝 App，P2 每次 5 点）、`qianwen_app`（千问 App，P2 每次 5 点）、`deepseek`、`yuanbao`（腾讯元宝）、`kimi`、`qianwen`（千问）、`wenxin`（文心一言）、`zhipu`（智谱清言）、`xunfei`（讯飞星火）、`metaso`（秘塔 AI 搜索）、`xiaohongshu`（小红书点点）。海外平台（`chatgpt`、`perplexity`、`gemini`、`google-ai-mode` 等）同一个 Key 也能用。实时列表和单价用 `client.platforms()` 查。

## 链接

- 产品介绍：https://maxaeo.cn/ai-visibility-api/?utm_source=npm&utm_medium=sdk-cn
- 开发者文档：https://maxaeo.cn/docs/developers/?utm_source=npm&utm_medium=sdk-cn
- 充值与价格：https://maxaeo.cn/developers/pricing?utm_source=npm&utm_medium=sdk-cn
- Python 版：`pip install maxaeo-cn`

## License

MIT
