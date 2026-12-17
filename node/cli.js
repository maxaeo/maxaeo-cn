#!/usr/bin/env node
// maxaeo-cn platforms | maxaeo-cn ask "问题" -p doubao,doubao_app --brand 品牌名 | maxaeo-cn get <task_id>
// ask / get 在这里输出（多显示商品卡等卡片，正文里的卡片占位符换成可读文字）；其余命令交给核心包。
import { parseArgs } from "node:util";
import { realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { MaxAEO, MaxAEOError, APIConnectionError, mentions, formatPrice, SIGNUP } from "./index.js";

const HELP = `maxaeo-cn：用 API 拿豆包、元宝、千问（网页和 App）等平台的真实回答和引用来源

用法：
  maxaeo-cn platforms                          看可用平台、单价和成功率
  maxaeo-cn ask "问题" -p doubao,doubao_app     问一题，可同时问多个平台
  maxaeo-cn get <task_id>                      按任务号取结果（不再扣点）

ask 常用参数：
  -p, --platforms   平台 ID，逗号分隔（不写默认 chatgpt）
  --brand           品牌名，逗号分隔，检查回答里有没有提到
  --p1              优先队列（点数是标准档的 2 倍）
  --no-answer       不打印回答正文

先设环境变量 MAXAEO_API_KEY，Key 在 https://maxaeo.cn/developers 创建。
`;

const TERMINAL = ["succeeded", "failed", "canceled"];
const LABELS = { video: "视频", image: "图片", ranking: "榜单", other: "其他" };

export function printTask(t, brands, showAnswer = true, log = console.log) {
  let head = `[${t.platform}] ${t.status}`;
  if (t.status === "succeeded") head += ` · ${t.credits} credits`;
  else if (t.error_message) head += ` · ${t.error_code}: ${t.error_message}`;
  log(head);
  if (t.status !== "succeeded") return;
  if (brands.length) {
    for (const [name, m] of Object.entries(mentions(t, brands))) {
      const inCards = m.cards.length ? `, 在 ${m.cards.length} 张商品卡里` : "";
      log(`  ${name}: ${m.mentioned ? `#${m.rank} in answer` : "not mentioned"}${m.sources.length ? `, in ${m.sources.length} source(s)` : ""}${inCards}`);
    }
  }
  const searched = MaxAEO.searchQueries(t);
  if (searched.length) log("  searched: " + searched.slice(0, 6).join(" | "));
  for (const r of MaxAEO.sources(t, { citedOnly: true }).slice(0, 8)) {
    log(`  - ${r.title || r.domain || ""} ${r.url || ""}`.trimEnd());
  }
  for (const p of MaxAEO.products(t).slice(0, 8)) {
    log(`  商品卡：${p.title}${p.price ? " " + formatPrice(p.price) : ""}${p.shop ? " · " + p.shop : ""} ${p.url}`.trimEnd());
  }
  const others = {};
  for (const c of MaxAEO.mediaCards(t)) if (c.type !== "product") others[c.type || "other"] = (others[c.type || "other"] || 0) + 1;
  const o = Object.entries(others);
  if (o.length) log("  其他卡片：" + o.map(([k, v]) => `${LABELS[k] || k} ${v} 张`).join("，"));
  if (showAnswer) log("\n" + MaxAEO.answerText(t, { cards: "inline" }) + "\n");
}

async function main(argv) {
  if (!argv.length || ["-h", "--help"].includes(argv[0])) {
    console.log(HELP);
    return 0;
  }
  const { values: o, positionals: pos } = parseArgs({
    args: argv,
    allowPositionals: true,
    strict: false,
    options: {
      platforms: { type: "string", short: "p", default: "chatgpt" },
      brand: { type: "string" },
      region: { type: "string" },
      country: { type: "string" },
      p1: { type: "boolean" },
      thinking: { type: "boolean" },
      "no-answer": { type: "boolean" },
      json: { type: "boolean" },
      help: { type: "boolean", short: "h" },
      version: { type: "boolean", short: "v" },
    },
  });
  const [cmd, arg] = pos;
  if (!["ask", "get"].includes(cmd) || !arg || o.json || o.help || o.version) {
    const { run } = await import("maxaeo/cli"); // platforms、--json、帮助等沿用核心包
    return run(argv);
  }
  const client = new MaxAEO({ region: o.region });
  const brands = (o.brand || "").split(",").map((s) => s.trim()).filter(Boolean);
  if (cmd === "get") {
    printTask(await client.get(arg), brands);
    return 0;
  }
  const platforms = o.platforms.split(",").map((s) => s.trim()).filter(Boolean);
  const opts = {};
  if (o.p1) opts.priority = 1;
  if (o.thinking) opts.thinking = true;
  if (o.country) opts.country = o.country;
  console.error(`正在问 ${platforms.join(", ")} …（一般 30 秒到 3 分钟）`);
  for (const t of await client.askMany(platforms, arg, opts)) {
    if (!TERMINAL.includes(t.status)) console.log(`[${t.platform}] 还在 ${t.status}，稍后查：maxaeo-cn get ${t.task_id}`);
    else printTask(t, brands, !o["no-answer"]);
  }
  return 0;
}

export async function run(argv) {
  process.env.MAXAEO_REGION ||= "cn";
  try {
    return await main(argv);
  } catch (e) {
    if (e instanceof MaxAEOError) {
      console.error(`错误 ${e.ret}：${e.messageZh}`);
      if (e.ret === 1030 && !e.messageZh.includes(SIGNUP)) console.error(SIGNUP);
      return 1;
    }
    if (e instanceof APIConnectionError) {
      console.error(`连接出错：${e.message}`);
      return 1;
    }
    throw e;
  }
}

const isMain = (() => {
  try {
    return realpathSync(process.argv[1]) === fileURLToPath(import.meta.url);
  } catch {
    return false;
  }
})();
if (isMain) run(process.argv.slice(2)).then((code) => process.exit(code));
