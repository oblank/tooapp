"""Structured bilingual content for the Noteit (简单记) article set.

Mirrors the layout of ``ziliao_content``: each article is a dict with paired
``[zh, en]`` values, and ``generate_noteit_articles.py`` renders one bilingual
page per article plus its indexable English twin under ``/en/``.

Categories drive the grouping of the combined articles hub.
"""

from __future__ import annotations

# Category key → (label_zh, label_en). Order here drives the hub section order.
CATEGORIES = {
    "start": ("入门与基础", "Getting Started"),
    "feature": ("核心功能", "Core Features"),
    "method": ("写作方法", "Journaling Methods"),
    "habit": ("习惯养成", "Building the Habit"),
    "wellness": ("情绪与心理", "Mind & Mood"),
    "people": ("场景与人群", "Use Cases"),
    "compare": ("对比与选择", "Comparisons"),
}

# Shared app copy reused across every Noteit article page.
APP = {
    "cta_top_zh": "Noteit（简单记）是一款本地优先的 AI 日记与笔记 App，用智能摘要帮你回溯思绪、留住生活，支持 iPhone、iPad 与 Mac。",
    "cta_top_en": "Noteit is a local-first AI journal and notes app that helps you capture thoughts and revisit your life with smart summaries. For iPhone, iPad and Mac.",
    "cta_bottom_zh": "免费下载 Noteit，从今天写下第一句开始。",
    "cta_bottom_en": "Download Noteit for free and start with a single sentence today.",
    "features": [
        ("<strong>AI 智能摘要：</strong>自动梳理长日记的要点，让回忆和复盘一目了然。",
         "<strong>AI summaries:</strong> automatically distill your long entries into key points so reflection is easy."),
        ("<strong>本地优先与隐私：</strong>内容默认存在设备本地，可用 Face ID / Touch ID 加锁，数据真正属于你。",
         "<strong>Local-first and private:</strong> your entries stay on your device by default and can be locked with Face ID or Touch ID."),
        ("<strong>时间轴回顾：</strong>「一年前的今天」把散落的记录串成时间线，随时回看自己的变化。",
         "<strong>Timeline review:</strong> an \"on this day\" view threads scattered entries into a timeline you can revisit."),
        ("<strong>全文搜索与多端同步：</strong>按关键词瞬间找到任何一条，标签、分类与记录在 iPhone、iPad、Mac 间通过 iCloud 同步。",
         "<strong>Full-text search and sync:</strong> find any entry by keyword instantly, with tags, categories and notes synced across iPhone, iPad and Mac via iCloud."),
    ],
}


def _load() -> list[dict]:
    from . import (  # noqa: WPS433 (late import keeps the parts tidy)
        part1_start,
        part2_feature,
        part3_method,
        part4_habit,
        part5_wellness,
        part6_people,
        part7_compare,
    )

    articles: list[dict] = []
    for module in (
        part1_start,
        part2_feature,
        part3_method,
        part4_habit,
        part5_wellness,
        part6_people,
        part7_compare,
    ):
        articles.extend(module.ARTICLES)
    return articles


ALL_ARTICLES: list[dict] = _load()
