"""命令行：maxaeo-cn platforms / maxaeo-cn ask "问题" -p doubao,doubao_app --brand 品牌名"""

import os
import sys
from collections import Counter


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


def main(argv=None):
    os.environ.setdefault("MAXAEO_REGION", "cn")
    from maxaeo import cli
    import maxaeo_cn as pkg
    cli.SIGNUP = pkg.SIGNUP
    cli.mentions = pkg.mentions
    if hasattr(cli, "_print_task"):
        core_print = cli.__dict__.setdefault("_core_print_task", cli._print_task)  # 多次调用 main 也只包一层
        cli._print_task = _with_cards(core_print, pkg)
    return cli.main(argv)


if __name__ == "__main__":
    sys.exit(main())
