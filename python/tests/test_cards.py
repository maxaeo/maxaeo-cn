import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import maxaeo_cn  # noqa: E402
import maxaeo_cn.cli  # noqa: E402
from maxaeo_cn import MaxAEO, mentions  # noqa: E402

TESTDATA = os.path.join(os.path.dirname(__file__), "..", "..", "testdata")


def load(name):
    with open(os.path.join(TESTDATA, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


APP = load("doubao_app")   # 豆包 App：4 张商品卡，正文里有占位符
WEB = load("doubao")       # 豆包网页：1 张视频卡，没有占位符


class MediaCardsTest(unittest.TestCase):
    def test_all_and_filter(self):
        self.assertEqual(len(MaxAEO.media_cards(APP)), 4)
        self.assertEqual(len(MaxAEO.media_cards(APP, "product")), 4)
        self.assertEqual(MaxAEO.media_cards(APP, "video"), [])
        self.assertEqual([c["type"] for c in MaxAEO.media_cards(WEB)], ["video"])

    def test_missing(self):
        self.assertEqual(MaxAEO.media_cards({}), [])
        self.assertEqual(MaxAEO.media_cards({"raw_result": {"mediaCards": None}}), [])
        self.assertEqual(MaxAEO.products({}), [])

    def test_instance_call(self):
        self.assertEqual(len(MaxAEO("k").products(APP)), 4)


class ProductsTest(unittest.TestCase):
    def test_flatten(self):
        ps = MaxAEO.products(APP)
        self.assertEqual([p["position"] for p in ps], [1, 2, 3, 4])
        first = ps[0]
        self.assertEqual(set(first), {"title", "price", "shop", "url", "image_url", "description", "anchor", "position"})
        self.assertEqual(first["title"], "狼途LT84")
        self.assertEqual(first["price"], "94 券后价")
        self.assertEqual(first["shop"], "狼途官方旗舰店")
        self.assertEqual(first["anchor"], "[](@replace=doubao_app_1)")
        self.assertTrue(first["url"].startswith("https://haohuo.jinritemai.com/"))
        self.assertTrue(first["image_url"])

    def test_no_products_on_web(self):
        self.assertEqual(MaxAEO.products(WEB), [])

    def test_position_counts_placeholders_not_cards(self):
        task = {
            "answer": "a [](@replace=x_1) b [](@replace=x_2)",
            "raw_result": {"mediaCards": [
                {"type": "product", "anchor": "[](@replace=x_2)", "items": [{"title": "B"}, {"title": "C"}]},
                {"type": "product", "anchor": "[](@replace=gone)", "items": [{"title": "D"}]},
                {"type": "product", "items": [{"title": "E"}]},
            ]},
        }
        self.assertEqual([(p["title"], p["position"]) for p in MaxAEO.products(task)],
                         [("B", 2), ("C", 2), ("D", None), ("E", None)])


class AnswerTextTest(unittest.TestCase):
    def test_strip_default(self):
        text = MaxAEO.answer_text(APP)
        self.assertNotIn("@replace", text)
        self.assertNotIn("\n\n\n", text)
        self.assertTrue(text.startswith("300 元以内"))
        self.assertIn("### 迈从 Ace68 V2", text)

    def test_keep(self):
        self.assertEqual(MaxAEO.answer_text(APP, cards="keep"), APP["answer"])

    def test_inline(self):
        text = MaxAEO.answer_text(APP, cards="inline")
        self.assertNotIn("@replace", text)
        self.assertIn("[商品：狼途LT84 ¥94 券后价]", text)
        self.assertIn("[商品：迈从Ace68 V2 ¥174.35 券后价]", text)
        self.assertLess(text.index("[商品：狼途LT84"), text.index("### 迈从"))

    def test_inline_other_types_and_unknown(self):
        task = {"answer": "x[](@replace=v)y[](@replace=i)z[](@replace=none)", "raw_result": {"mediaCards": [
            {"type": "video", "anchor": "[](@replace=v)", "items": [{"title": "测评"}]},
            {"type": "image", "anchor": "[](@replace=i)", "items": [{"imageUrl": "u"}]},
        ]}}
        self.assertEqual(MaxAEO.answer_text(task, cards="inline"), "x[视频：测评]y[图片]z")
        self.assertEqual(MaxAEO.answer_text(task), "xyz")

    def test_web_unchanged(self):
        self.assertEqual(MaxAEO.answer_text(WEB), WEB["answer"])
        self.assertEqual(MaxAEO.answer_text(WEB, cards="inline"), WEB["answer"])

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            MaxAEO.answer_text(APP, cards="html")


class MentionsTest(unittest.TestCase):
    def test_same_as_core_without_cards(self):
        names = ["狼蛛", "RK98", "没有的品牌"]
        core = __import__("maxaeo").mentions(WEB, names)
        ours = mentions(WEB, names)
        for n in names:
            self.assertEqual({k: v for k, v in ours[n].items() if k != "cards"}, core[n])
            self.assertEqual(ours[n]["cards"], [])

    def test_card_title_and_shop_count(self):
        # 正文写的是「狼途 LT84」（有空格），「狼途LT84」只在商品卡标题里；「东勤」只在店铺名里
        m = mentions(APP, ["迈从", "狼途LT84", "东勤", "雷柏"])
        self.assertEqual(m["狼途LT84"]["cards"], ["狼途LT84"])
        self.assertTrue(m["狼途LT84"]["mentioned"])
        self.assertTrue(m["东勤"]["mentioned"])
        self.assertEqual(m["东勤"]["cards"], ["瓦尔基里VK87 V2"])
        self.assertFalse(m["雷柏"]["mentioned"])
        self.assertIsNone(m["雷柏"]["rank"])
        # 排名：狼途LT84 的卡插在迈从段落之前，东勤的卡在迈从之后
        self.assertEqual([m[n]["rank"] for n in ("狼途LT84", "迈从", "东勤")], [1, 2, 3])

    def test_include_cards_false(self):
        m = mentions(APP, ["迈从", "狼途LT84"], include_cards=False)
        self.assertFalse(m["狼途LT84"]["mentioned"])
        self.assertEqual(m["狼途LT84"]["cards"], ["狼途LT84"])
        self.assertEqual(m["迈从"]["rank"], 1)


class CliTest(unittest.TestCase):
    def run_get(self, task, *args):
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"MAXAEO_API_KEY": "k"}), \
                mock.patch("maxaeo.client.MaxAEO.get", return_value=task), \
                contextlib.redirect_stdout(out):
            code = maxaeo_cn.cli.main(["get", "task_x", *args])
        self.assertEqual(code, 0)
        return out.getvalue()

    def test_get_shows_products_and_inline_answer(self):
        out = self.run_get(APP, "--brand", "狼途LT84")
        self.assertIn("商品卡：狼途LT84 ¥94 券后价 · 狼途官方旗舰店", out)
        self.assertIn("狼途LT84: 在 1 张商品卡里", out)
        self.assertIn("[商品：迈从Ace68 V2 ¥174.35 券后价]", out)
        self.assertNotIn("@replace", out)
        self.assertEqual(out.count("商品卡：狼途LT84"), 1)  # 再调一次 main 也不会重复包装
        self.assertEqual(self.run_get(APP).count("商品卡：狼途LT84"), 1)

    def test_get_web_other_cards(self):
        out = self.run_get(WEB)
        self.assertIn("其他卡片：视频 1 张", out)

    def test_serve_answer_is_readable(self):
        from maxaeo import openai_server
        core = openai_server.Gateway.ask
        self.addCleanup(setattr, openai_server.Gateway, "ask", core)
        with mock.patch.dict(openai_server.__dict__, {"_core_ask": lambda self, c, p, q: APP}):
            maxaeo_cn.cli._readable_gateway(maxaeo_cn)
            task = openai_server.Gateway.ask(None, None, "doubao_app", "q")
        body = openai_server.chat_completion(task, "doubao_app", "q")["choices"][0]["message"]["content"]
        self.assertIn("[商品：迈从Ace68 V2 ¥174.35 券后价]", body)
        self.assertNotIn("@replace", body)


if __name__ == "__main__":
    unittest.main()
