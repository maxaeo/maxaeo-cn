import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { MaxAEO, mentions } from "../index.js";
import { mentions as coreMentions } from "maxaeo";
import { printTask } from "../cli.js";

const load = (name) => JSON.parse(readFileSync(new URL(`../../testdata/${name}.json`, import.meta.url), "utf8"));
const APP = load("doubao_app"); // 豆包 App：4 张商品卡，正文里有占位符
const WEB = load("doubao"); // 豆包网页：1 张视频卡，没有占位符

test("mediaCards: all and filter", () => {
  assert.equal(MaxAEO.mediaCards(APP).length, 4);
  assert.equal(MaxAEO.mediaCards(APP, { type: "product" }).length, 4);
  assert.deepEqual(MaxAEO.mediaCards(APP, { type: "video" }), []);
  assert.deepEqual(MaxAEO.mediaCards(WEB).map((c) => c.type), ["video"]);
  assert.deepEqual(MaxAEO.mediaCards({}), []);
  assert.deepEqual(MaxAEO.products({}), []);
});

test("products: flatten", () => {
  const ps = MaxAEO.products(APP);
  assert.deepEqual(ps.map((p) => p.position), [1, 2, 3, 4]);
  assert.deepEqual(Object.keys(ps[0]).sort(), ["anchor", "description", "image_url", "position", "price", "shop", "title", "url"]);
  assert.equal(ps[0].title, "狼途LT84");
  assert.equal(ps[0].price, "94 券后价");
  assert.equal(ps[0].shop, "狼途官方旗舰店");
  assert.equal(ps[0].anchor, "[](@replace=doubao_app_1)");
  assert.match(ps[0].url, /^https:\/\/haohuo\.jinritemai\.com\//);
  assert.ok(ps[0].image_url);
  assert.deepEqual(MaxAEO.products(WEB), []);
});

test("products: position counts placeholders, not cards", () => {
  const task = {
    answer: "a [](@replace=x_1) b [](@replace=x_2)",
    raw_result: { mediaCards: [
      { type: "product", anchor: "[](@replace=x_2)", items: [{ title: "B" }, { title: "C" }] },
      { type: "product", anchor: "[](@replace=gone)", items: [{ title: "D" }] },
      { type: "product", items: [{ title: "E" }] },
    ] },
  };
  assert.deepEqual(MaxAEO.products(task).map((p) => [p.title, p.position]), [["B", 2], ["C", 2], ["D", null], ["E", null]]);
});

test("answerText: strip / keep / inline", () => {
  const s = MaxAEO.answerText(APP);
  assert.ok(!s.includes("@replace") && !s.includes("\n\n\n"));
  assert.ok(s.startsWith("300 元以内") && s.includes("### 迈从 Ace68 V2"));
  assert.equal(MaxAEO.answerText(APP, { cards: "keep" }), APP.answer);
  const i = MaxAEO.answerText(APP, { cards: "inline" });
  assert.ok(!i.includes("@replace"));
  assert.ok(i.includes("[商品：狼途LT84 ¥94 券后价]"));
  assert.ok(i.includes("[商品：迈从Ace68 V2 ¥174.35 券后价]"));
  assert.ok(i.indexOf("[商品：狼途LT84") < i.indexOf("### 迈从"));
  assert.equal(MaxAEO.answerText(WEB), WEB.answer);
  assert.equal(MaxAEO.answerText(WEB, { cards: "inline" }), WEB.answer);
  assert.throws(() => MaxAEO.answerText(APP, { cards: "html" }));
});

test("answerText: other card types and unknown placeholders", () => {
  const task = { answer: "x[](@replace=v)y[](@replace=i)z[](@replace=none)", raw_result: { mediaCards: [
    { type: "video", anchor: "[](@replace=v)", items: [{ title: "测评" }] },
    { type: "image", anchor: "[](@replace=i)", items: [{ imageUrl: "u" }] },
  ] } };
  assert.equal(MaxAEO.answerText(task, { cards: "inline" }), "x[视频：测评]y[图片]z");
  assert.equal(MaxAEO.answerText(task), "xyz");
});

test("mentions: same as core when no product cards", () => {
  const names = ["狼蛛", "RK98", "没有的品牌"];
  const core = coreMentions(WEB, names);
  const ours = mentions(WEB, names);
  for (const n of names) {
    const { cards, ...rest } = ours[n];
    assert.deepEqual(rest, core[n]);
    assert.deepEqual(cards, []);
  }
});

test("mentions: product title and shop count", () => {
  // 正文写的是「狼途 LT84」（有空格），「狼途LT84」只在商品卡标题里；「东勤」只在店铺名里
  const m = mentions(APP, ["迈从", "狼途LT84", "东勤", "雷柏"]);
  assert.deepEqual(m["狼途LT84"].cards, ["狼途LT84"]);
  assert.equal(m["狼途LT84"].mentioned, true);
  assert.deepEqual(m["东勤"].cards, ["瓦尔基里VK87 V2"]);
  assert.equal(m["雷柏"].mentioned, false);
  assert.equal(m["雷柏"].rank, null);
  assert.deepEqual(["狼途LT84", "迈从", "东勤"].map((n) => m[n].rank), [1, 2, 3]);
  const off = mentions(APP, ["迈从", "狼途LT84"], { includeCards: false });
  assert.equal(off["狼途LT84"].mentioned, false);
  assert.deepEqual(off["狼途LT84"].cards, ["狼途LT84"]);
  assert.equal(off["迈从"].rank, 1);
});

test("cli printTask shows product cards and inline answer", () => {
  const lines = [];
  printTask(APP, ["狼途LT84"], true, (s) => lines.push(s));
  const out = lines.join("\n");
  assert.ok(out.includes("商品卡：狼途LT84 ¥94 券后价 · 狼途官方旗舰店"));
  assert.ok(out.includes("狼途LT84: #1 in answer, 在 1 张商品卡里"));
  assert.ok(out.includes("[商品：迈从Ace68 V2 ¥174.35 券后价]"));
  assert.ok(!out.includes("@replace"));
  const web = [];
  printTask(WEB, [], false, (s) => web.push(s));
  assert.ok(web.join("\n").includes("其他卡片：视频 1 张"));
});
