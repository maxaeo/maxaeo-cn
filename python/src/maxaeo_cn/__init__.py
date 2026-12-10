"""maxaeo-cn：MaxAEO 开放 API 的国内版客户端（默认走 maxaeo.cn）。

用代码向豆包、DeepSeek、腾讯元宝、Kimi、千问、文心一言等平台提问，拿到网页端真实回答、
引用来源和 AI 搜了哪些词。功能和 `maxaeo` 包完全一样，只是默认连国内站、报错提示是中文。
"""

import os

import maxaeo as _core
from maxaeo import (  # noqa: F401
    APIConnectionError,
    AuthenticationError,
    InsufficientCreditsError,
    MaxAEOError,
    PlatformUnavailableError,
    RateLimitError,
    TaskNotFoundError,
    mentions,
)

__version__ = "0.1.0"

SIGNUP = "新账号送 100 点：https://maxaeo.cn/developers/?utm_source=pypi&utm_medium=sdk-cn"


class MaxAEO(_core.MaxAEO):
    """默认 region="cn"（maxaeo.cn）。同一个 Key 在国内站、国际站都能用。"""

    def __init__(self, api_key=None, *, region="cn", **kwargs):
        if not (api_key or os.environ.get("MAXAEO_API_KEY", "").strip()):
            raise AuthenticationError(
                1030,
                "缺少 API Key：传 api_key= 或设置环境变量 MAXAEO_API_KEY。" + SIGNUP,
                "Missing API key",
            )
        super().__init__(api_key, region=region, **kwargs)
        self.user_agent = f"maxaeo-cn-python/{__version__} (+maxaeo-python/{_core.__version__})"


__all__ = [
    "MaxAEO", "mentions", "MaxAEOError", "AuthenticationError", "InsufficientCreditsError",
    "RateLimitError", "PlatformUnavailableError", "TaskNotFoundError", "APIConnectionError",
]
