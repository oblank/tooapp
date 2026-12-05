"""Structured bilingual content for the PhotoMeta (片语) article set.

Mirrors the layout of ``noteit_content`` / ``ziliao_content``: each article is a
dict with paired ``[zh, en]`` values, and ``generate_photometa_articles.py``
renders one bilingual page per article plus its indexable English twin under
``/en/``.

Categories drive the grouping of the combined articles hub.
"""

from __future__ import annotations

# Category key → (label_zh, label_en). Order here drives the hub section order.
CATEGORIES = {
    "start": ("入门与基础", "Getting Started"),
    "feature": ("核心功能", "Core Features"),
    "exif": ("EXIF 与参数", "EXIF & Settings"),
    "design": ("设计与美学", "Design & Aesthetics"),
    "usecase": ("场景与人群", "Use Cases"),
    "tips": ("技巧与工作流", "Tips & Workflows"),
    "compare": ("对比与选择", "Comparisons"),
}

# Shared app copy reused across every PhotoMeta article page.
APP = {
    "cta_top_zh": "片语 PhotoMeta 把照片的 EXIF——相机、镜头、光圈、快门、ISO——连同你写下的标题与心情，排进手工模板，一键导出精美照片卡片。支持 iPhone、iPad 与 Mac。",
    "cta_top_en": "PhotoMeta turns a photo's EXIF — camera, lens, aperture, shutter, ISO — plus your own title and mood into handcrafted photo cards you can export in one tap. For iPhone, iPad and Mac.",
    "cta_bottom_zh": "免费下载片语 PhotoMeta，把 EXIF 与心情排进手工模板，一键导出分享。",
    "cta_bottom_en": "Download PhotoMeta for free and frame your EXIF and words into cards worth sharing.",
    "features": [
        ("<strong>多款手工模板：</strong>经典白边、胶片风格、极简留白、深色质感，持续增加。",
         "<strong>Handcrafted templates:</strong> classic white border, film look, minimal whitespace, deep-tone textures — with more added over time."),
        ("<strong>精准 EXIF 呈现：</strong>相机、镜头、光圈、快门、ISO 每个字段独立显示或隐藏，画面更清爽。",
         "<strong>Precise EXIF display:</strong> camera, lens, aperture, shutter and ISO can each be shown or hidden independently."),
        ("<strong>标题与心情：</strong>标题符号、文字配色、对齐自由组合，内置思源宋体，中文开箱即用。",
         "<strong>Titles and moods:</strong> freely combine glyphs, colors and alignment, with Source Han Serif built in for Chinese."),
        ("<strong>本地处理与隐私：</strong>EXIF 读取、排版与导出全在设备上完成，照片始终留在你的设备里。",
         "<strong>On-device and private:</strong> EXIF parsing, layout and export all happen on-device — your photos never leave it."),
    ],
}


def _load() -> list[dict]:
    from . import (  # noqa: WPS433 (late import keeps the parts tidy)
        part1_start,
        part2_feature,
        part3_exif,
        part4_design,
        part5_usecase,
        part6_tips,
        part7_compare,
    )

    articles: list[dict] = []
    for module in (
        part1_start,
        part2_feature,
        part3_exif,
        part4_design,
        part5_usecase,
        part6_tips,
        part7_compare,
    ):
        articles.extend(module.ARTICLES)
    return articles


ALL_ARTICLES: list[dict] = _load()
