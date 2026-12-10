"""命令行：maxaeo-cn platforms / maxaeo-cn ask "问题" -p doubao,deepseek --brand 品牌名"""

import os
import sys


def main(argv=None):
    os.environ.setdefault("MAXAEO_REGION", "cn")
    from maxaeo import cli
    from . import SIGNUP
    cli.SIGNUP = SIGNUP
    return cli.main(argv)


if __name__ == "__main__":
    sys.exit(main())
