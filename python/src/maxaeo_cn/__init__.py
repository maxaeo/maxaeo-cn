"""maxaeo-cn：MaxAEO 开放 API 的国内版客户端（默认走 maxaeo.cn）。

用代码向豆包（网页 / App）、DeepSeek、腾讯元宝、Kimi、千问、文心一言等平台提问，拿到真实回答、
引用来源和 AI 搜了哪些词。功能和 `maxaeo` 包一样，只是默认连国内站、报错提示是中文，
另外能读豆包 App 回答里的商品卡等卡片（media_cards / products / answer_text）。
"""

import os
import re
from typing import Any, Dict, Iterable, List, Optional

import maxaeo as _core
from maxaeo import (  # noqa: F401
    APIConnectionError,
    AuthenticationError,
    InsufficientCreditsError,
    MaxAEOError,
    PlatformUnavailableError,
    RateLimitError,
    TaskNotFoundError,
)

__version__ = "0.3.2"

SIGNUP = "新账号送 100 点：https://maxaeo.cn/developers/?utm_source=pypi&utm_medium=sdk-cn"

Task = Dict[str, Any]

# 卡片在正文里的占位符，如 [](@replace=doubao_app_1)
PLACEHOLDER = re.compile(r"\[[^\]]*\]\(@replace=[^)]*\)")
CARD_LABELS = {"product": "商品", "video": "视频", "image": "图片", "ranking": "榜单"}


def _answer(task: Task) -> str:
    return task.get("answer") or (task.get("raw_result") or {}).get("rawContent") or ""


def _price(price: Any) -> str:
    p = str(price or "").strip()
    return p if not p or p[0] in "¥￥" else "¥" + p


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

    @staticmethod
    def media_cards(task: Task, type: Optional[str] = None) -> List[Dict[str, Any]]:
        """回答里的卡片（豆包 App 的商品卡、视频卡等）。type 可选 product / video / image / ranking / other。"""
        cards = (task.get("raw_result") or {}).get("mediaCards") or []
        return [c for c in cards if type is None or c.get("type") == type]

    @staticmethod
    def products(task: Task) -> List[Dict[str, Any]]:
        """商品卡拍平成列表。position = 这张卡的占位符是正文里第几个卡片位（从 1 起），
        正文里没有它的占位符时为 None。"""
        slots = PLACEHOLDER.findall(_answer(task))
        out = []
        for card in MaxAEO.media_cards(task, "product"):
            anchor = card.get("anchor") or ""
            position = slots.index(anchor) + 1 if anchor in slots else None
            for it in card.get("items") or []:
                out.append({
                    "title": it.get("title") or "",
                    "price": it.get("price") or "",
                    "shop": it.get("source") or "",
                    "url": it.get("url") or "",
                    "image_url": it.get("imageUrl") or "",
                    "description": it.get("description") or "",
                    "anchor": anchor,
                    "position": position,
                })
        return out

    @staticmethod
    def answer_text(task: Task, cards: str = "strip") -> str:
        """回答正文。cards="strip" 去掉卡片占位符（默认）；"keep" 原样返回；
        "inline" 把占位符换成可读文字，如「[商品：狼途LT84 ¥94 券后价]」。"""
        text = _answer(task)
        if cards == "keep":
            return text
        if cards not in ("strip", "inline"):
            raise ValueError('cards 只能是 "strip"、"keep" 或 "inline"')
        by_anchor = {c.get("anchor"): c for c in MaxAEO.media_cards(task) if c.get("anchor")}

        def readable(m):
            card = by_anchor.get(m.group(0))
            if cards == "strip" or not card:
                return ""
            kind = card.get("type")
            parts = []
            for it in card.get("items") or []:
                s = it.get("title") or ""
                if kind == "product" and it.get("price"):
                    s = f"{s} {_price(it['price'])}".strip()
                if s:
                    parts.append(s)
            label = CARD_LABELS.get(kind, "卡片")
            return f"[{label}：{'；'.join(parts)}]" if parts else f"[{label}]"

        text, n = PLACEHOLDER.subn(readable, text)
        return re.sub(r"\n{3,}", "\n\n", text).strip() if n else text


def mentions(task: Task, names: Iterable[str], *, include_cards: bool = True) -> Dict[str, Any]:
    """每个品牌名在回答里排第几、哪些引用来源提到了它、哪些商品卡里有它。

    >>> mentions(task, ["狼途", "迈从"])
    {'狼途': {'mentioned': True, 'rank': 1, 'sources': [...], 'cards': ['狼途LT84']}, ...}

    和 `maxaeo.mentions` 一样，多一个字段 `cards`：标题或店铺名含这个名字的商品卡标题。
    include_cards=True（默认）时，只出现在商品卡里的名字也算提到，排名按卡片在正文里插入的位置算；
    include_cards=False 时 mentioned / rank 只看正文，和 `maxaeo.mentions` 完全一致。
    """
    names = list(names)
    found = _core.mentions(task, names)
    text = _answer(task)
    lower = text.lower()
    positions = {}
    for name in names:
        n = name.lower()
        hits = [p for p in MaxAEO.products(task) if n in f"{p['title']} {p['shop']}".lower()]
        found[name]["cards"] = [p["title"] or p["shop"] for p in hits]
        pos = lower.find(n)
        if pos < 0 and include_cards and hits:
            at = [text.find(p["anchor"]) for p in hits if p["anchor"] and p["anchor"] in text]
            pos = min(at) if at else len(text)
        if pos >= 0:
            positions[name] = pos
    if include_cards:
        for name, v in found.items():
            v["mentioned"] = name in positions
            v["rank"] = None
        for rank, (_, n) in enumerate(sorted((p, n) for n, p in positions.items()), 1):
            found[n]["rank"] = rank
    return found


__all__ = [
    "MaxAEO", "mentions", "MaxAEOError", "AuthenticationError", "InsufficientCreditsError",
    "RateLimitError", "PlatformUnavailableError", "TaskNotFoundError", "APIConnectionError",
]
