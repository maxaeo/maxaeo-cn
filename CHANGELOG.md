# 更新记录

## 2026-12-17 · Python 0.3.3 / Node.js 0.2.2

- 说明里加上元宝 App（`yuanbao_app`）和千问 App（`qianwen_app`），P2 都是每次 5 点。商品卡的取法和豆包 App 一样，实测通过。

## 2026-12-17 · Python 0.3.2

- `maxaeo-cn serve`：豆包 App 回答里的卡片占位符换成「[商品：名称 ¥价格]」，接进来的工具能直接读到商品名；`/v1/responses` 的搜索动作带上来源网页列表。

## 2026-12-17 · Python 0.3.1 / Node.js 0.2.1

- 豆包 App（`doubao_app`）降价，P2 每次 5 点（原 12 点）、P1 每次 10 点，说明已更新。
- 命令行 `--help` 改成中文说明。

## 2026-12-16 · Python 0.3.0 / Node.js 0.2.0

- 支持豆包 App（平台 ID `doubao_app`，在手机豆包 App 里真实提问，P2 每次 12 点）。
- 新增 `media_cards()` / `mediaCards()`：读回答里的卡片（商品、视频、图片、榜单等），可按类型过滤。
- 新增 `products()`：商品卡拍平成列表（名称、价格、店铺、链接、图片、说明、占位符、在正文里第几个卡片位）。
- 新增 `answer_text()` / `answerText()`：去掉正文里的卡片占位符，或换成「[商品：名称 ¥价格]」这类可读文字。
- `mentions()` 多一个字段 `cards`，商品卡标题和店铺名里出现的品牌也算提到；传 `include_cards=False` / `{ includeCards: false }` 和以前完全一样。
- 命令行 `ask` / `get` 会列出商品卡，正文里的卡片位写成可读文字。

## 2026-12-14 · Python 0.2.0

- `maxaeo-cn serve`：兼容 OpenAI 的本地接口。

## 2026-12-10 · Python / Node.js 0.1.0

- 首发：国内版客户端，默认走 maxaeo.cn，报错提示中文。
