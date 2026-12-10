import { test } from "node:test";
import assert from "node:assert/strict";
import { MaxAEO, AuthenticationError, mentions } from "../index.js";

test("default region cn", () => {
  assert.match(new MaxAEO({ apiKey: "k" }).baseUrl, /^https:\/\/maxaeo\.cn\//);
  assert.match(new MaxAEO({ apiKey: "k", region: "global" }).baseUrl, /^https:\/\/maxaeo\.ai\//);
});
test("missing key in Chinese", () => {
  delete process.env.MAXAEO_API_KEY;
  assert.throws(() => new MaxAEO(), (e) => e instanceof AuthenticationError && e.messageZh.includes("缺少 API Key"));
});
test("re-exports", () => assert.equal(typeof mentions, "function"));
