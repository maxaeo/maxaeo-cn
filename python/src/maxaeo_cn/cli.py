"""命令行：maxaeo-cn platforms / maxaeo-cn ask "问题" -p doubao,doubao_app --brand 品牌名"""

import os
import sys
from collections import Counter

HELP = """maxaeo-cn：用 API 拿豆包、元宝、千问（网页和 App）等平台的真实回答和引用来源

用法：
  maxaeo-cn platforms                          看可用平台、单价和成功率
  maxaeo-cn ask "问题" -p doubao,doubao_app     问一题，可同时问多个平台
  maxaeo-cn get <task_id>                      按任务号取结果（不再扣点）
  maxaeo-cn serve                              在本机起兼容 OpenAI 的接口

ask 常用参数：
  -p, --platforms   平台 ID，逗号分隔（不写默认 chatgpt）
  --brand           品牌名，逗号分隔，检查回答里有没有提到
  --p1              优先队列（点数是标准档的 2 倍）
  --no-answer       不打印回答正文

先设环境变量 MAXAEO_API_KEY，Key 在 https://maxaeo.cn/developers 创建。
"""


def _with_cards(print_task, pkg):
    """在核心包的输出后面加上卡片（豆包 App 的商品卡等），正文里的卡片占位符换成可读文字。"""

    def _print_task(task, brands, show_answer=True):
        print_task(task, brands, show_answer=False)
        if task.get("status") != "succeeded":
            return
        MaxAEO = pkg.MaxAEO
        for name, m in pkg.mentions(task, brands).items() if brands else ():
            if m["cards"]:
                print(f"  {name}: 在 {len(m['cards'])} 张商品卡里")
        for p in MaxAEO.products(task)[:8]:
            line = f"  商品卡：{p['title']}"
            if p["price"]:
                line += " " + pkg._price(p["price"])
            if p["shop"]:
                line += f" · {p['shop']}"
            print(f"{line} {p['url']}".rstrip())
        others = Counter(c.get("type") or "other" for c in MaxAEO.media_cards(task) if c.get("type") != "product")
        if others:
            print("  其他卡片：" + "，".join(f"{pkg.CARD_LABELS.get(k, k)} {v} 张" for k, v in others.items()))
        if show_answer:
            print()
            print(MaxAEO.answer_text(task, cards="inline"))
            print()

    return _print_task


def _readable_gateway(pkg):
    """serve：把正文里的卡片占位符换成「[商品：名称 ¥价格]」，接进来的工具才读得到商品名。"""
    from maxaeo import openai_server
    core_ask = openai_server.__dict__.setdefault("_core_ask", openai_server.Gateway.ask)

    def ask(self, client, platform, prompt):
        task = core_ask(self, client, platform, prompt)
        return dict(task, answer=pkg.MaxAEO.answer_text(task, cards="inline"))

    openai_server.Gateway.ask = ask


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(HELP)
        return 0
    os.environ.setdefault("MAXAEO_REGION", "cn")
    from maxaeo import cli
    import maxaeo_cn as pkg
    cli.SIGNUP = pkg.SIGNUP
    cli.mentions = pkg.mentions
    if hasattr(cli, "_print_task"):
        core_print = cli.__dict__.setdefault("_core_print_task", cli._print_task)  # 多次调用 main 也只包一层
        cli._print_task = _with_cards(core_print, pkg)
    _readable_gateway(pkg)
    return cli.main(argv)


if __name__ == "__main__":
    sys.exit(main())
