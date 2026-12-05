"""Structured bilingual content for the 知了 (RSS reader) article set.

Mirrors the layout of ``mahjong_content``: each article is a dict with paired
``[zh, en]`` values, and ``generate_ziliao_articles.py`` renders one bilingual
page per article plus its indexable English twin under ``/en/``.

Categories drive the grouping of the combined articles hub.
"""

from __future__ import annotations

# Category key → (label_zh, label_en). Order here drives the hub section order.
CATEGORIES = {
    "start": ("入门与基础", "Getting Started"),
    "feature": ("核心功能", "Core Features"),
    "efficiency": ("阅读效率", "Reading Efficiency"),
    "people": ("场景与人群", "Use Cases"),
    "feeds": ("订阅源指南", "Feeds & Sources"),
    "sync": ("同步与平台", "Sync & Platforms"),
    "compare": ("对比与选择", "Comparisons"),
}

# Shared app copy reused across every 知了 article page.
APP = {
    "cta_top_zh": "知了是一款 RSS 智能聚合阅读器，用 AI 摘要帮你高效获取信息，告别信息过载。支持 iPhone、iPad 与 Mac。",
    "cta_top_en": "知了 is a smart RSS reader with AI summaries that helps you absorb what matters. For iPhone, iPad and Mac.",
    "cta_bottom_zh": "免费下载知了，让阅读重新变得专注而高效。",
    "cta_bottom_en": "Download 知了 for free and make reading focused and efficient again.",
    "features": [
        ("<strong>AI 文章摘要：</strong>一键生成要点，先判断是否值得深读，再决定投入多少时间。",
         "<strong>AI article summaries:</strong> generate the key points in one tap and decide what is worth reading deeply."),
        ("<strong>全平台 RSS 支持：</strong>兼容 RSS 2.0、Atom 与主流平台，博客、新闻、播客一网打尽。",
         "<strong>Universal RSS support:</strong> works with RSS 2.0, Atom and the sources you already follow — blogs, news and podcasts."),
        ("<strong>沉浸式阅读与离线缓存：</strong>纯净排版去广告，刷新即自动缓存，飞行模式也能读。",
         "<strong>Immersive reading with offline cache:</strong> clean typography without ads, cached automatically so you can read in airplane mode."),
        ("<strong>多端同步：</strong>订阅源、已读状态与收藏在 iPhone、iPad、Mac 之间无缝同步。",
         "<strong>Multi-device sync:</strong> feeds, read status and favourites stay in sync across iPhone, iPad and Mac."),
    ],
}


def _load() -> list[dict]:
    from . import (  # noqa: WPS433 (late import keeps the parts tidy)
        part1_start,
        part2_feature,
        part3_efficiency,
        part4_people,
        part5_feeds,
        part6_sync,
        part7_compare,
    )

    articles: list[dict] = []
    for module in (
        part1_start,
        part2_feature,
        part3_efficiency,
        part4_people,
        part5_feeds,
        part6_sync,
        part7_compare,
    ):
        articles.extend(module.ARTICLES)
    return articles


ALL_ARTICLES: list[dict] = _load()
