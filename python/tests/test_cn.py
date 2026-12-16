import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import maxaeo_cn  # noqa: E402


class CnTest(unittest.TestCase):
    def test_default_region_cn(self):
        c = maxaeo_cn.MaxAEO("k")
        self.assertTrue(c.base_url.startswith("https://maxaeo.cn/"))
        self.assertIn("maxaeo-cn-python/", c.user_agent)

    def test_global_still_possible(self):
        self.assertTrue(maxaeo_cn.MaxAEO("k", region="global").base_url.startswith("https://maxaeo.ai/"))

    def test_missing_key_chinese(self):
        os.environ.pop("MAXAEO_API_KEY", None)
        with self.assertRaises(maxaeo_cn.AuthenticationError) as cm:
            maxaeo_cn.MaxAEO()
        self.assertIn("缺少 API Key", cm.exception.message)

    def test_reexports(self):
        self.assertIs(maxaeo_cn.MaxAEOError, __import__("maxaeo").MaxAEOError)
        self.assertTrue(callable(maxaeo_cn.mentions))  # 国内包自己的 mentions，多算商品卡


if __name__ == "__main__":
    unittest.main()
