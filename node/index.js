// maxaeo-cn：MaxAEO 开放 API 国内版客户端，默认走 maxaeo.cn，报错提示中文。
// 用代码拿豆包（网页 / App）、DeepSeek、腾讯元宝、Kimi、千问等 AI 的真实回答、引用来源和搜索词，
// 另外能读豆包 App 回答里的商品卡等卡片（mediaCards / products / answerText）。
import { MaxAEO as Core, AuthenticationError, mentions as coreMentions } from "maxaeo";
export * from "maxaeo";

export const VERSION_CN = "0.2.0";
export const SIGNUP = "新账号送 100 点：https://maxaeo.cn/developers/?utm_source=npm&utm_medium=sdk-cn";

// 卡片在正文里的占位符，如 [](@replace=doubao_app_1)
const PLACEHOLDER = /\[[^\]]*\]\(@replace=[^)]*\)/g;
const CARD_LABELS = { product: "商品", video: "视频", image: "图片", ranking: "榜单" };
const answerOf = (task) => task?.answer || task?.raw_result?.rawContent || "";
export const formatPrice = (price) => {
  const p = String(price ?? "").trim();
  return !p || "¥￥".includes(p[0]) ? p : "¥" + p;
};

export class MaxAEO extends Core {
  constructor(opts = {}) {
    const key = (opts.apiKey || process.env.MAXAEO_API_KEY || "").trim();
    if (!key) throw new AuthenticationError(1030, "缺少 API Key：传 apiKey 或设置环境变量 MAXAEO_API_KEY。" + SIGNUP, "Missing API key");
    super({ region: "cn", ...opts });
  }

  /** 回答里的卡片（豆包 App 的商品卡、视频卡等）。type 可选 product / video / image / ranking / other。 */
  static mediaCards(task, { type } = {}) {
    const cards = task?.raw_result?.mediaCards || [];
    return type ? cards.filter((c) => c.type === type) : cards;
  }

  /** 商品卡拍平成列表。position = 这张卡的占位符是正文里第几个卡片位（从 1 起），正文里没有时为 null。 */
  static products(task) {
    const slots = answerOf(task).match(PLACEHOLDER) || [];
    const out = [];
    for (const card of MaxAEO.mediaCards(task, { type: "product" })) {
      const anchor = card.anchor || "";
      const i = anchor ? slots.indexOf(anchor) : -1;
      for (const it of card.items || []) {
        out.push({
          title: it.title || "",
          price: it.price || "",
          shop: it.source || "",
          url: it.url || "",
          image_url: it.imageUrl || "",
          description: it.description || "",
          anchor,
          position: i >= 0 ? i + 1 : null,
        });
      }
    }
    return out;
  }

  /** 回答正文。cards: "strip" 去掉卡片占位符（默认）；"keep" 原样；"inline" 换成「[商品：狼途LT84 ¥94 券后价]」这类文字。 */
  static answerText(task, { cards = "strip" } = {}) {
    const text = answerOf(task);
    if (cards === "keep") return text;
    if (cards !== "strip" && cards !== "inline") throw new Error('cards 只能是 "strip"、"keep" 或 "inline"');
    const byAnchor = new Map(MaxAEO.mediaCards(task).filter((c) => c.anchor).map((c) => [c.anchor, c]));
    let n = 0;
    const out = text.replace(PLACEHOLDER, (m) => {
      n++;
      const card = byAnchor.get(m);
      if (cards === "strip" || !card) return "";
      const parts = (card.items || [])
        .map((it) => (card.type === "product" && it.price ? `${it.title || ""} ${formatPrice(it.price)}`.trim() : it.title || ""))
        .filter(Boolean);
      const label = CARD_LABELS[card.type] || "卡片";
      return parts.length ? `[${label}：${parts.join("；")}]` : `[${label}]`;
    });
    return n ? out.replace(/\n{3,}/g, "\n\n").trim() : text;
  }
}

/**
 * 每个品牌名在回答里排第几、哪些引用来源提到了它、哪些商品卡里有它。
 * 和 maxaeo 的 mentions 一样，多一个字段 cards：标题或店铺名含这个名字的商品卡标题。
 * includeCards（默认 true）时，只出现在商品卡里的名字也算提到，排名按卡片在正文里插入的位置算；
 * includeCards: false 时 mentioned / rank 只看正文，和 maxaeo 的 mentions 完全一致。
 */
export function mentions(task, names, { includeCards = true } = {}) {
  const found = coreMentions(task, names);
  const text = answerOf(task);
  const lower = text.toLowerCase();
  const products = MaxAEO.products(task);
  const positions = new Map();
  for (const name of names) {
    const n = name.toLowerCase();
    const hits = products.filter((p) => `${p.title} ${p.shop}`.toLowerCase().includes(n));
    found[name].cards = hits.map((p) => p.title || p.shop);
    let pos = lower.indexOf(n);
    if (pos < 0 && includeCards && hits.length) {
      const at = hits.filter((p) => p.anchor && text.includes(p.anchor)).map((p) => text.indexOf(p.anchor));
      pos = at.length ? Math.min(...at) : text.length;
    }
    if (pos >= 0) positions.set(name, pos);
  }
  if (includeCards) {
    for (const [name, v] of Object.entries(found)) {
      v.mentioned = positions.has(name);
      v.rank = null;
    }
    [...positions].sort((a, b) => a[1] - b[1]).forEach(([name], i) => (found[name].rank = i + 1));
  }
  return found;
}

export default MaxAEO;
