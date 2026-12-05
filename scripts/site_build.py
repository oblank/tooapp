#!/usr/bin/env python3
"""Single source of truth for the *combined* articles hub, sitemap and feed.

The site now hosts four bilingual article sets, each rendered by its own
generator into ``/articles/<slug>.html`` (+ the ``/en`` twin):

  * 片语 (PhotoMeta cards)    — generate_photometa_articles.py
  * 麻将 (Mahjong AI)        — generate_mahjong_articles.py
  * 知了 (RSS reader)         — generate_ziliao_articles.py
  * Noteit (简单记, journal)  — generate_noteit_articles.py

Those generators only write their own *pages*. The outputs that span every set
— the hub at ``/articles/``, ``sitemap.xml`` and ``feed.xml`` — live here, so
that a single run of any one generator can rebuild the shared outputs from
*all* sets. Without this, whichever generator ran last would win and the hub /
sitemap / feed would silently drop the newer sets.

Because the sets reuse the same category keys (start/feature/people/compare),
the hub cannot merge them into one flat category list — it groups by *app*
first, then by that app's own categories.

Usage (normally invoked from a set generator's ``main()``):
    from site_build import write_all
    write_all()
"""

from __future__ import annotations

import html
import json
from pathlib import Path

# App-agnostic render helpers are reused so the hub shares one visual contract
# with the per-app article pages. Importing the mahjong generator here is safe:
# it only pulls in data at import time, never runs its own main().
import generate_mahjong_articles as mj
from generate_mahjong_articles import (
    APPLE_SVG,
    attr,
    bi_attr,
    bi_text,
    hreflang_block,
)

from ziliao_content import (
    ALL_ARTICLES as ZILIAO_ARTICLES,
    CATEGORIES as ZILIAO_CATEGORIES,
    APP as ZILIAO_APP,
)
from noteit_content import (
    ALL_ARTICLES as NOTEIT_ARTICLES,
    CATEGORIES as NOTEIT_CATEGORIES,
    APP as NOTEIT_APP,
)
from photometa_content import (
    ALL_ARTICLES as PHOTOMETA_ARTICLES,
    CATEGORIES as PHOTOMETA_CATEGORIES,
    APP as PHOTOMETA_APP,
)

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "articles"
EN_ARTICLES_DIR = ROOT / "en" / "articles"
SITEMAP = ROOT / "sitemap.xml"
FEED = ROOT / "feed.xml"
SITE = "https://tooapp.com"

NOTEIT_STORE_ZH = (
    "https://apps.apple.com/cn/app/"
    "%E7%AE%80%E5%8D%95%E8%AE%B0-%E7%A7%81%E5%AF%86%E6%97%A5%E8%AE%B0%E7%AC%94%E8%AE%B0-"
    "%E5%86%99%E4%BD%9C%E4%B8%8E%E7%94%9F%E6%B4%BB%E8%AE%B0%E5%BD%95-ai%E6%94%AF%E6%8C%81/id1659178001?uo=4"
)
NOTEIT_STORE_EN = "https://apps.apple.com/us/app/noteit-ai-journal-notes-diary/id1659178001"

# Ordered newest set first: the hub and feed lead with the freshest content,
# and the newest app fronts the hub's download CTA.
SETS = [
    {
        "id": "photometa",
        "name_zh": "片语 PhotoMeta",
        "name_en": "PhotoMeta",
        "app_page": "/apps/photometa.html",
        "app_page_en": "/en/apps/photometa.html",
        "app_icon": "/assets/img/apps/photometa/icon.jpg",
        "store_zh": "https://apps.apple.com/cn/app/id6809475233",
        "store_en": "https://apps.apple.com/us/app/photometa-photo-cards/id6809475233",
        "accent": "#5E5CE6",
        "published": "2026-12-05",
        "feed_pub": "Fri, 05 Dec 2026 00:00:00 +0800",
        "cta_top_zh": PHOTOMETA_APP["cta_top_zh"],
        "cta_top_en": PHOTOMETA_APP["cta_top_en"],
        "articles": PHOTOMETA_ARTICLES,
        "categories": PHOTOMETA_CATEGORIES,
    },
    {
        "id": "noteit",
        "name_zh": "Noteit · 简单记",
        "name_en": "Noteit",
        "app_page": "/apps/noteit.html",
        "app_page_en": "/en/apps/noteit.html",
        "app_icon": "/assets/img/apps/noteit/icon.jpg",
        "store_zh": NOTEIT_STORE_ZH,
        "store_en": NOTEIT_STORE_EN,
        "accent": "#30D158",
        "published": "2026-12-05",
        "feed_pub": "Fri, 05 Dec 2026 00:00:00 +0800",
        "cta_top_zh": NOTEIT_APP["cta_top_zh"],
        "cta_top_en": NOTEIT_APP["cta_top_en"],
        "articles": NOTEIT_ARTICLES,
        "categories": NOTEIT_CATEGORIES,
    },
    {
        "id": "ziliao",
        "name_zh": "知了 RSS",
        "name_en": "知了 RSS",
        "app_page": "/apps/rss-reader.html",
        "app_page_en": "/en/apps/rss-reader.html",
        "app_icon": "/assets/img/apps/rss-reader/icon.jpg",
        "store_zh": (
            "https://apps.apple.com/cn/app/"
            "%E7%9F%A5%E4%BA%86-rss%E6%99%BA%E8%83%BD%E8%81%9A%E5%90%88%E9%98%85%E8%AF%BB/"
            "id1525056652?uo=4"
        ),
        "store_en": (
            "https://apps.apple.com/us/app/"
            "%E7%9F%A5%E4%BA%86-rss%E6%99%BA%E8%83%BD%E8%81%9A%E5%90%88%E9%98%85%E8%AF%BB/"
            "id1525056652?uo=4"
        ),
        "accent": "#5E5CE6",
        "published": "2026-12-05",
        "feed_pub": "Fri, 05 Dec 2026 00:00:00 +0800",
        "cta_top_zh": ZILIAO_APP["cta_top_zh"],
        "cta_top_en": ZILIAO_APP["cta_top_en"],
        "articles": ZILIAO_ARTICLES,
        "categories": ZILIAO_CATEGORIES,
    },
    {
        "id": "mahjong",
        "name_zh": "麻将 AI",
        "name_en": "Mahjong AI",
        "app_page": "/apps/mahjong-ai.html",
        "app_page_en": "/en/apps/mahjong-ai.html",
        "app_icon": "/assets/img/apps/mahjong-ai/icon.jpg",
        "store_zh": mj.APP_STORE,
        "store_en": mj.APP_STORE_EN,
        "accent": "#FF9F0A",
        "published": mj.PUBLISHED,
        "feed_pub": "Sat, 15 Nov 2026 00:00:00 +0800",
        "cta_top_zh": mj.APP["cta_top_zh"],
        "cta_top_en": mj.APP["cta_top_en"],
        "articles": mj.ALL_ARTICLES,
        "categories": mj.CATEGORIES,
    },
]

TOTAL = sum(len(s["articles"]) for s in SETS)
FEATURED = SETS[0]  # newest set fronts the hub CTA
OG_IMAGE = SITE + FEATURED["app_icon"]
# The hub's own lastmod tracks the newest set so hreflang dates stay sensible.
HUB_LASTMOD = max(s["published"] for s in SETS)


# The hub accent tracks the featured (newest) set so the hero, eyebrow and
# CTA tint stay in step when a newer set is promoted to the front.
HUB_STYLE = """<style>
    .hub-hero { padding-block: var(--sp-16) var(--sp-10); background: linear-gradient(160deg, color-mix(in srgb, __ACCENT__ 8%, var(--surface)) 0%, var(--surface) 100%); }
    .hub-hero-inner { max-width: 760px; }
    .hub-eyebrow { font-size: var(--size-sm); font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; color: __ACCENT__; margin-bottom: var(--sp-4); }
    .hub-title { font-size: clamp(var(--size-2xl), 4vw, var(--size-4xl)); margin-bottom: var(--sp-6); }
    .hub-sub { font-size: var(--size-md); color: var(--text-secondary); max-width: 62ch; }
    .hub-wrap { max-width: 920px; margin-inline: auto; padding-block: var(--sp-12); }
    .hub-app { margin-bottom: var(--sp-16); }
    .hub-app-head { display: flex; align-items: center; gap: var(--sp-3); margin-bottom: var(--sp-6); padding-bottom: var(--sp-3); border-bottom: 2px solid var(--border-subtle); }
    .hub-app-icon { width: 40px; height: 40px; border-radius: 10px; object-fit: cover; flex-shrink: 0; }
    .hub-app-name { font-size: var(--size-2xl); margin: 0; }
    .hub-group { margin-bottom: var(--sp-8); }
    .hub-group h3 { font-size: var(--size-lg); margin-bottom: var(--sp-4); }
    .hub-list { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: 1fr 1fr; gap: var(--sp-2) var(--sp-6); }
    .hub-list li { padding: var(--sp-2) 0; border-bottom: 1px solid var(--border-subtle); }
    .hub-list a { color: var(--text-secondary); font-size: var(--size-sm); }
    .hub-list a:hover { color: var(--blue); }
    @media (max-width: 640px) { .hub-list { grid-template-columns: 1fr; } }
  </style>"""


def _app_callout(s: dict, lang: str) -> str:
    """Generic download callout for a set, matching the per-app article CTA."""
    store = s["store_en"] if lang == "en" else s["store_zh"]
    page = s["app_page_en"] if lang == "en" else s["app_page"]
    name = s["name_en"] if lang == "en" else s["name_zh"]
    if lang == "en":
        detail = f'\n          <a href="{page}" class="btn btn-card-detail">Learn More</a>'
        return f"""<div class="app-callout">
      <img class="app-callout-icon" src="{s['app_icon']}" alt="{attr(name)} app icon" width="64" height="64" loading="lazy">
      <div class="app-callout-body">
        <p class="app-callout-name">{attr(name)}</p>
        <p class="app-callout-desc">{attr(s['cta_top_en'])}</p>
        <div class="cta-group">
          <a href="{store}" class="btn btn-store" target="_blank" rel="noopener"
             aria-label="Download {attr(name)} on the App Store">
            {APPLE_SVG}
            <span>Free Download</span>
          </a>{detail}
        </div>
      </div>
    </div>"""
    return f"""<div class="app-callout">
      <img class="app-callout-icon" src="{s['app_icon']}" alt="{attr(name)} 图标" width="64" height="64" loading="lazy">
      <div class="app-callout-body">
        <p class="app-callout-name">{attr(name)}</p>
        <p class="app-callout-desc" data-zh="{attr(s['cta_top_zh'])}" data-en="{attr(s['cta_top_en'])}">{s['cta_top_zh']}</p>
        <div class="cta-group">
          <a href="{store}" class="btn btn-store" target="_blank" rel="noopener"
             aria-label="在 App Store 下载 {attr(name)}">
            {APPLE_SVG}
            <span data-zh="免费下载" data-en="Free Download">免费下载</span>
          </a>
          <a href="{page}" class="btn btn-card-detail" data-zh="查看详情" data-en="Learn More">查看详情</a>
        </div>
      </div>
    </div>"""


def header_nav(lang: str, zh_url: str) -> str:
    """Generic header for the combined hub — nav is set-agnostic."""
    if lang == "zh":
        return """<header class="site-header">
  <div class="container header-inner">
    <a href="/" class="logo" aria-label="Too Apps 首页">
      <span class="logo-mark">Too</span>
      <span class="logo-mark">Apps</span>
    </a>
    <nav class="site-nav" aria-label="主导航">
      <a href="/#apps" data-zh="全部应用" data-en="All Apps">全部应用</a>
      <a href="/articles/" data-zh="文章" data-en="Articles">文章</a>
    </nav>
    <button class="lang-toggle" aria-label="Switch language / 切换语言" type="button">
      <span class="lang-zh" aria-hidden="true">EN</span>
      <span class="lang-en" aria-hidden="true">中文</span>
    </button>
  </div>
</header>"""
    return f"""<header class="site-header">
  <div class="container header-inner">
    <a href="/en/" class="logo" aria-label="Too Apps home">
      <span class="logo-mark">Too</span>
      <span class="logo-mark">Apps</span>
    </a>
    <nav class="site-nav" aria-label="Main navigation">
      <a href="/en/#apps">All Apps</a>
      <a href="/en/articles/">Articles</a>
    </nav>
    <a class="lang-toggle" href="{zh_url}" hreflang="zh-Hans" aria-label="切换到中文 / Switch to Chinese">
      <span>中文</span>
    </a>
  </div>
</header>"""


def footer(lang: str, zh_url: str) -> str:
    """Generic footer — lists all apps so the hub can reach every set."""
    if lang == "zh":
        return """<footer class="site-footer">
  <div class="container footer-inner">
    <div class="footer-brand">
      <a href="/" class="logo" aria-label="Too Apps 首页">
        <span class="logo-mark">Too</span><span class="logo-mark">Apps</span>
      </a>
      <p class="footer-tagline" data-zh="独立开发 · 用心打磨" data-en="Indie crafted · Made with care">独立开发 · 用心打磨</p>
    </div>
    <nav class="footer-nav" aria-label="页脚导航">
      <a href="/" data-zh="首页" data-en="Home">首页</a>
      <a href="/articles/" data-zh="文章" data-en="Articles">文章</a>
      <a href="/apps/photometa.html" data-zh="片语" data-en="PhotoMeta">片语</a>
      <a href="/apps/noteit.html" data-zh="Noteit" data-en="Noteit">Noteit</a>
      <a href="/apps/rss-reader.html" data-zh="知了" data-en="知了 RSS">知了</a>
      <a href="/apps/mahjong-ai.html" data-zh="Mahjong AI" data-en="Mahjong AI">Mahjong AI</a>
    </nav>
    <p class="footer-legal">
      <span data-zh="© 2026 oBlank. 保留所有权利。" data-en="© 2026 Yuhao Deng. All rights reserved.">© 2026 oBlank. 保留所有权利。</span>
    </p>
  </div>
</footer>"""
    return """<footer class="site-footer">
  <div class="container footer-inner">
    <div class="footer-brand">
      <a href="/en/" class="logo" aria-label="Too Apps home">
        <span class="logo-mark">Too</span><span class="logo-mark">Apps</span>
      </a>
      <p class="footer-tagline">Indie crafted · Made with care</p>
    </div>
    <nav class="footer-nav" aria-label="Footer navigation">
      <a href="/en/">Home</a>
      <a href="/en/articles/">Articles</a>
      <a href="/en/apps/photometa.html">PhotoMeta</a>
      <a href="/en/apps/noteit.html">Noteit</a>
      <a href="/en/apps/rss-reader.html">知了 RSS</a>
      <a href="/en/apps/mahjong-ai.html">Mahjong AI</a>
    </nav>
    <p class="footer-legal">
      <span>© 2026 Yuhao Deng. All rights reserved.</span>
    </p>
  </div>
</footer>"""


def _app_blocks(s: dict, lang: str, link_prefix: str) -> str:
    """One app's section: <h2> app name, then an <h3> + list per category."""
    by_cat: dict[str, list[dict]] = {}
    for a in s["articles"]:
        by_cat.setdefault(a["cat"], []).append(a)

    groups = []
    for key, (label_zh, label_en) in s["categories"].items():
        items = by_cat.get(key)
        if not items:
            continue
        links = "".join(
            f'\n            <li><a href="{link_prefix}{a["slug"]}.html" '
            f'{bi_attr(a["title"][0], a["title"][1], lang)}>'
            f'{bi_text(a["title"][0], a["title"][1], lang)}</a></li>'
            for a in items
        )
        groups.append(
            f"""
        <section class="hub-group">
          <h3 {bi_attr(label_zh, label_en, lang)}>{bi_text(label_zh, label_en, lang)}</h3>
          <ul class="hub-list">{links}
          </ul>
        </section>"""
        )

    name_zh, name_en = s["name_zh"], s["name_en"]
    return f"""
      <section class="hub-app" id="{s['id']}">
        <div class="hub-app-head">
          <img class="hub-app-icon" src="{s['app_icon']}" alt="{attr(name_en)} app icon" width="40" height="40" loading="lazy">
          <h2 class="hub-app-name" {bi_attr(name_zh, name_en, lang)}>{bi_text(name_zh, name_en, lang)}</h2>
        </div>
{"".join(groups)}
      </section>"""


def render_hub(lang: str) -> str:
    """Combined hub across all sets, grouped by app, then by category."""
    zh_url = f"{SITE}/articles/"
    en_url = f"{SITE}/en/articles/"
    url = zh_url if lang == "zh" else en_url
    link_prefix = "/articles/" if lang == "zh" else "/en/articles/"

    body = "".join(_app_blocks(s, lang, link_prefix) for s in SETS)

    ld_name = "文章总览 · Articles" if lang == "zh" else "Articles Hub"
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": ld_name,
        "url": url,
        "inLanguage": "zh-Hans" if lang == "zh" else "en",
        "author": {"@type": "Person", "name": "Yuhao Deng", "alternateName": "oBlank", "url": f"{SITE}/"},
        "publisher": {"@type": "Organization", "name": "Too Apps", "url": f"{SITE}/"},
    }

    if lang == "zh":
        html_attr, oglocale, oglocale_alt = 'lang="zh-Hans" data-lang="zh"', "zh_CN", "en_US"
        doc_title = "文章总览 | Too Apps Articles"
        meta_desc = (
            f"共 {TOTAL} 篇中英双语文章：片语照片卡片、Noteit 日记笔记、知了 RSS 阅读器，以及麻将规则与策略。"
            "| Bilingual articles on PhotoMeta photo cards, Noteit, the 知了 RSS reader and mahjong."
        )
        og_desc = f"共 {TOTAL} 篇中英双语文章：片语 + Noteit + 知了 + 麻将。"
        tw_title = "Too Apps Articles"
        tw_desc = meta_desc
        rss_link = '  <link rel="alternate" type="application/rss+xml" title="文章 · Articles" href="/feed.xml">\n'
        breadcrumb = """  <nav class="breadcrumb" aria-label="面包屑导航">
    <a href="/" data-zh="首页" data-en="Home">首页</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <span aria-current="page" data-zh="文章" data-en="Articles">文章</span>
  </nav>"""
        hub_sub_zh = f"片语照片卡片、Noteit 日记笔记、知了 RSS 阅读器，以及麻将规则与策略——共 {TOTAL} 篇中英双语文章。"
        hub_sub_en = f"Guides to PhotoMeta photo cards, Noteit, the 知了 RSS reader and mahjong — {TOTAL} bilingual articles."
    else:
        html_attr, oglocale, oglocale_alt = 'lang="en" data-lang="en"', "en_US", "zh_CN"
        doc_title = "Articles Hub | Too Apps"
        meta_desc = (
            f"{TOTAL} bilingual articles: PhotoMeta photo cards, Noteit journaling, "
            "the 知了 RSS reader, and mahjong rules and strategy."
        )
        og_desc = meta_desc
        tw_title = "Too Apps Articles"
        tw_desc = meta_desc
        rss_link = ""
        breadcrumb = """  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="/en/">Home</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <span aria-current="page">Articles</span>
  </nav>"""
        hub_sub_zh = f"Guides to PhotoMeta photo cards, Noteit, the 知了 RSS reader and mahjong — {TOTAL} bilingual articles."
        hub_sub_en = hub_sub_zh

    return f"""<!DOCTYPE html>
<html {html_attr}>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(doc_title)}</title>
  <meta name="description" content="{attr(meta_desc)}">
  <meta name="author" content="Yuhao Deng · oBlank">
  <link rel="canonical" href="{url}">
{hreflang_block(zh_url, en_url)}{rss_link}
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{attr(doc_title)}">
  <meta property="og:description" content="{attr(og_desc)}">
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:locale" content="{oglocale}">
  <meta property="og:locale:alternate" content="{oglocale_alt}">
  <meta property="og:site_name" content="Too Apps">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{attr(tw_title)}">
  <meta name="twitter:description" content="{attr(tw_desc)}">
  <meta name="twitter:image" content="{OG_IMAGE}">
  <meta name="theme-color" content="{FEATURED['accent']}">
  <link rel="icon" type="image/svg+xml" href="/assets/img/favicon.svg">
  <script type="application/ld+json">
  {json.dumps(ld, ensure_ascii=False, indent=2)}
  </script>
  <link rel="stylesheet" href="/assets/css/site.css">
  {HUB_STYLE.replace("__ACCENT__", FEATURED['accent'])}
</head>
<body>
{header_nav(lang, zh_url)}
<div class="container">
{breadcrumb}
</div>
<section class="hub-hero">
  <div class="container hub-hero-inner">
    <p class="hub-eyebrow" {bi_attr("应用 · 阅读 · 写作 · AI", "Apps · Reading · Writing · AI", lang)}>{bi_text("应用 · 阅读 · 写作 · AI", "Apps · Reading · Writing · AI", lang)}</p>
    <h1 class="hub-title" {bi_attr("文章总览", "Articles Hub", lang)}>{bi_text("文章总览", "Articles Hub", lang)}</h1>
    <p class="hub-sub" {bi_attr(hub_sub_zh, hub_sub_en, lang)}>
      {bi_text(hub_sub_zh, hub_sub_en, lang)}
    </p>
    {_app_callout(FEATURED, lang)}
  </div>
</section>
<main class="container hub-wrap">
{body}
</main>
{footer(lang, zh_url)}
<script src="/assets/js/site.js"></script>
</body>
</html>
"""


# ── Combined sitemap ──────────────────────────────────────────────────────
def write_sitemap() -> None:
    def url_entry(loc: str, lastmod: str, freq: str, priority: str, pair=None) -> list[str]:
        out = [
            "  <url>",
            f"    <loc>{loc}</loc>",
            f"    <lastmod>{lastmod}</lastmod>",
            f"    <changefreq>{freq}</changefreq>",
            f"    <priority>{priority}</priority>",
        ]
        if pair:
            zh, en = pair
            out.append(f'    <xhtml:link rel="alternate" hreflang="zh-Hans" href="{zh}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{en}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{zh}"/>')
        out.append("  </url>")
        out.append("")
        return out

    # Static page pairs from the mahjong generator, minus its own hub entry
    # (re-added below with the combined lastmod).
    pairs = [
        p for p in mj.PAGE_PAIRS
        if p[0] not in ("/articles/", "/en/articles/")
    ]
    pairs.append(("/articles/", "/en/articles/", HUB_LASTMOD, "0.7", "weekly"))
    for s in SETS:
        for a in s["articles"]:
            zh_path = f"/articles/{a['slug']}.html"
            pairs.append((zh_path, f"/en{zh_path}", s["published"], "0.6", "monthly"))

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
        "",
    ]
    for zh_path, en_path, lastmod, priority, freq in pairs:
        zh_url, en_url = SITE + zh_path, SITE + en_path
        parts += url_entry(zh_url, lastmod, freq, priority, pair=(zh_url, en_url))
        parts += url_entry(en_url, lastmod, freq, priority, pair=(zh_url, en_url))
    for path, lastmod, priority, freq in mj.SOLO_URLS:
        parts += url_entry(SITE + path, lastmod, freq, priority)
    parts.append("</urlset>")
    parts.append("")
    SITEMAP.write_text("\n".join(parts), encoding="utf-8")


def write_feed() -> None:
    """Emit one combined RSS 2.0 feed covering every article set."""
    items = []
    for s in SETS:  # newest set first
        for a in s["articles"]:
            link = f"{SITE}/articles/{a['slug']}.html"
            desc = f"{a['summary'][0]} — {a['summary'][1]}"
            items.append(
                "    <item>\n"
                f"      <title>{html.escape(a['title'][0])}</title>\n"
                f"      <link>{link}</link>\n"
                f'      <guid isPermaLink="true">{link}</guid>\n'
                f"      <description>{html.escape(desc)}</description>\n"
                f"      <pubDate>{s['feed_pub']}</pubDate>\n"
                "    </item>"
            )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>文章 · Articles — Too Apps</title>\n"
        f"    <link>{SITE}/articles/</link>\n"
        "    <description>中英双语文章：片语照片卡片、Noteit 日记笔记、知了 RSS 阅读器，以及麻将规则与策略。"
        "Bilingual articles on PhotoMeta photo cards, Noteit, the 知了 RSS reader and mahjong.</description>\n"
        "    <language>zh-cn</language>\n"
        f'    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        f"    <lastBuildDate>{SETS[0]['feed_pub']}</lastBuildDate>\n"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )
    FEED.write_text(feed, encoding="utf-8")


def write_all() -> None:
    """Write the combined hub (zh + en), sitemap and feed for every set."""
    ARTICLES_DIR.mkdir(exist_ok=True)
    EN_ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    (ARTICLES_DIR / "index.html").write_text(render_hub("zh"), encoding="utf-8")
    (EN_ARTICLES_DIR / "index.html").write_text(render_hub("en"), encoding="utf-8")
    write_sitemap()
    write_feed()
    print(
        f"site_build: hub + sitemap + feed for {len(SETS)} sets "
        f"({TOTAL} articles: " + ", ".join(f"{s['id']}={len(s['articles'])}" for s in SETS) + ")"
    )


if __name__ == "__main__":
    write_all()
