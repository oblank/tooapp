#!/usr/bin/env python3
"""Generate the bilingual Mahjong AI SEO article set.

Renders one static, SEO-ready HTML page per article from the structured,
bilingual content in ``scripts/mahjong_content``. Also regenerates the
articles hub page and rewrites ``sitemap.xml`` so the new pages are indexable.

Usage:
    python3 scripts/generate_mahjong_articles.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from mahjong_content import ALL_ARTICLES, CATEGORIES, APP

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "articles"
EN_DIR = ROOT / "en"
EN_ARTICLES_DIR = EN_DIR / "articles"
SITEMAP = ROOT / "sitemap.xml"
FEED = ROOT / "feed.xml"
SITE = "https://tooapp.com"
PUBLISHED = "2026-11-15"

APP_STORE = "https://apps.apple.com/cn/app/id6758575182"
# English pages link to the US storefront (same app, localized slug).
APP_STORE_EN = "https://apps.apple.com/us/app/mahjong-ai-mahjong-assistant/id6758575182"
APP_PAGE = "/apps/mahjong-ai.html"
APP_ICON = "/assets/img/apps/mahjong-ai/icon.jpg"
OG_IMAGE = SITE + APP_ICON

APPLE_SVG = (
    '<svg class="icon-apple" viewBox="0 0 24 24" aria-hidden="true"><path d="M18.71 19.5c-.83 '
    "1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32"
    "-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 "
    "3.29.87.78 0 2.26-1.07 3.8-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 "
    "3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 "
    '1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/></svg>'
)


# ── Page-specific styles (mirrors the existing article page) ──────────────
PAGE_STYLE = """<style>
    .article-hero {
      padding-block: var(--sp-16) var(--sp-12);
      background: linear-gradient(160deg,
        color-mix(in srgb, #FF9F0A 8%, var(--surface)) 0%,
        var(--surface) 100%);
    }
    .article-hero-inner { max-width: 760px; }
    .article-eyebrow {
      font-size: var(--size-sm);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #FF9F0A;
      margin-bottom: var(--sp-4);
    }
    .article-hero-title {
      font-size: clamp(var(--size-2xl), 4vw, var(--size-4xl));
      margin-bottom: var(--sp-6);
    }
    .article-hero-summary {
      font-size: var(--size-md);
      color: var(--text-secondary);
      margin-bottom: var(--sp-8);
      max-width: 58ch;
    }
    .article-meta {
      font-size: var(--size-xs);
      color: var(--text-tertiary);
      margin-bottom: var(--sp-8);
    }
    .article-layout {
      display: grid;
      grid-template-columns: 1fr min(680px, 100%) 1fr;
      gap: var(--sp-8);
      padding-block: var(--sp-16);
    }
    .article-layout > * { grid-column: 2; }
    .prose h2 {
      font-size: var(--size-xl);
      margin-top: var(--sp-12);
      margin-bottom: var(--sp-4);
    }
    .prose h3 {
      font-size: var(--size-lg);
      margin-top: var(--sp-8);
      margin-bottom: var(--sp-3);
    }
    .prose p {
      font-size: var(--size-base);
      color: var(--text-secondary);
      margin-bottom: var(--sp-6);
      max-width: none;
    }
    .prose ul, .prose ol {
      margin-bottom: var(--sp-6);
      padding-left: var(--sp-6);
    }
    .prose li {
      font-size: var(--size-base);
      color: var(--text-secondary);
      margin-bottom: var(--sp-2);
    }
    .prose strong { color: var(--text-primary); }
    .app-callout {
      background: var(--surface-raised);
      border-radius: var(--radius-lg);
      border: 1px solid var(--border-subtle);
      padding: var(--sp-6);
      display: flex;
      gap: var(--sp-4);
      align-items: flex-start;
      margin-block: var(--sp-8);
    }
    .app-callout-icon {
      width: 64px;
      height: 64px;
      border-radius: 14px;
      flex-shrink: 0;
      object-fit: cover;
    }
    .app-callout-body { flex: 1; }
    .app-callout-name {
      font-size: var(--size-lg);
      font-weight: 700;
      margin-bottom: var(--sp-1);
    }
    .app-callout-desc {
      font-size: var(--size-sm);
      color: var(--text-secondary);
      margin-bottom: var(--sp-4);
      max-width: none;
    }
    .app-callout .cta-group { flex-wrap: wrap; }
    .tip-box {
      background: color-mix(in srgb, #FF9F0A 8%, var(--surface));
      border-left: 4px solid #FF9F0A;
      border-radius: 0 var(--radius-md) var(--radius-md) 0;
      padding: var(--sp-4) var(--sp-6);
      margin-block: var(--sp-6);
    }
    .tip-box p { margin-bottom: 0; font-size: var(--size-sm); }
    .tip-label {
      font-size: var(--size-xs);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #FF9F0A;
      margin-bottom: var(--sp-2);
    }
    .breadcrumb {
      font-size: var(--size-xs);
      color: var(--text-tertiary);
      padding-block: var(--sp-4);
      display: flex;
      gap: var(--sp-2);
      align-items: center;
    }
    .breadcrumb a { color: var(--text-secondary); }
    .breadcrumb a:hover { color: var(--blue); }
    .breadcrumb-sep { color: var(--text-tertiary); }
    @media (max-width: 768px) {
      .app-callout { flex-direction: column; }
      .article-layout { grid-template-columns: 1fr; padding-inline: var(--sp-4); }
      .article-layout > * { grid-column: 1; }
    }
  </style>"""


def attr(text: str) -> str:
    """Escape text for use inside an HTML attribute."""
    return html.escape(text, quote=True)


# Two rendering modes share one content source:
#   lang == "zh" → a single document carrying both languages in data-zh/data-en
#                  (the site's client-side fallback for the Chinese pages);
#   lang == "en" → a plain English document at /en/ that search engines can index
#                  on its own (no data attributes — the text IS the content).
# The helpers below keep both modes in lockstep so the two languages never drift.

def dual(zh: str, en: str, tag: str = "span") -> str:
    """Chinese document: element whose text swaps with the site language toggle."""
    return f'<{tag} data-zh="{attr(zh)}" data-en="{attr(en)}">{zh}</{tag}>'


def bi_attr(zh: str, en: str, lang: str) -> str:
    """Attribute fragment for an element that carries its own text (h2/p/li…)."""
    return f'data-zh="{attr(zh)}" data-en="{attr(en)}"' if lang == "zh" else ""


def bi_text(zh: str, en: str, lang: str) -> str:
    """Visible text for an element whose language is chosen at render time."""
    return zh if lang == "zh" else en


def bi(zh: str, en: str, lang: str, tag: str = "span") -> str:
    """Render an element bilingual on zh pages, English-only on en pages."""
    if lang == "zh":
        return dual(zh, en, tag)
    return f"<{tag}>{en}</{tag}>"


def hreflang_block(zh_url: str, en_url: str) -> str:
    """Reciprocal hreflang links — required so Google maps the zh↔en pair."""
    return (
        f'  <link rel="alternate" hreflang="zh-Hans" href="{zh_url}">\n'
        f'  <link rel="alternate" hreflang="en" href="{en_url}">\n'
        f'  <link rel="alternate" hreflang="x-default" href="{zh_url}">\n'
    )


def header_nav(lang: str, zh_url: str) -> str:
    """Site header. The language toggle becomes a real link to the other language:
    /en on the Chinese pages, back to the Chinese page on the English ones."""
    if lang == "zh":
        return """<header class="site-header">
  <div class="container header-inner">
    <a href="/" class="logo" aria-label="Too Apps 首页">
      <span class="logo-mark">Too</span>
      <span class="logo-mark">Apps</span>
    </a>
    <nav class="site-nav" aria-label="主导航">
      <a href="/#apps" data-zh="全部应用" data-en="All Apps">全部应用</a>
      <a href="/articles/" data-zh="麻将文章" data-en="Mahjong Articles">麻将文章</a>
      <a href="/apps/mahjong-ai.html" data-zh="Mahjong AI" data-en="Mahjong AI">Mahjong AI</a>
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
      <a href="/en/articles/">Mahjong Articles</a>
      <a href="/en/apps/mahjong-ai.html">Mahjong AI</a>
    </nav>
    <a class="lang-toggle" href="{zh_url}" hreflang="zh-Hans" aria-label="切换到中文 / Switch to Chinese">
      <span>中文</span>
    </a>
  </div>
</header>"""


def footer(lang: str, zh_url: str) -> str:
    """Site footer. On English pages every link points into /en/."""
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
      <a href="/articles/" data-zh="麻将文章" data-en="Mahjong Articles">麻将文章</a>
      <a href="/apps/mahjong-ai.html" data-zh="Mahjong AI" data-en="Mahjong AI">Mahjong AI</a>
      <a href="/apps/noteit.html" data-zh="Noteit" data-en="Noteit">Noteit</a>
      <a href="/apps/rss-reader.html" data-zh="知了" data-en="知了 RSS">知了</a>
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
      <a href="/en/articles/">Mahjong Articles</a>
      <a href="/en/apps/mahjong-ai.html">Mahjong AI</a>
      <a href="/en/apps/noteit.html">Noteit</a>
      <a href="/en/apps/rss-reader.html">知了 RSS</a>
    </nav>
    <p class="footer-legal">
      <span>© 2026 Yuhao Deng. All rights reserved.</span>
    </p>
  </div>
</footer>"""


def app_callout(desc_zh: str, desc_en: str, btn_zh: str, btn_en: str, lang: str, detail: bool = True) -> str:
    store = APP_STORE_EN if lang == "en" else APP_STORE
    if lang == "en":
        detail_link = (
            f'\n          <a href="/en/apps/mahjong-ai.html" class="btn btn-card-detail">Learn More</a>'
            if detail else ""
        )
        return f"""<div class="app-callout">
      <img class="app-callout-icon" src="{APP_ICON}" alt="Mahjong AI app icon" width="64" height="64" loading="lazy">
      <div class="app-callout-body">
        <p class="app-callout-name">Mahjong AI</p>
        <p class="app-callout-desc">{desc_en}</p>
        <div class="cta-group">
          <a href="{store}" class="btn btn-store" target="_blank" rel="noopener"
             aria-label="Download Mahjong AI on the App Store">
            {APPLE_SVG}
            <span>{btn_en}</span>
          </a>{detail_link}
        </div>
      </div>
    </div>"""
    detail_link = (
        f'\n          <a href="{APP_PAGE}" class="btn btn-card-detail" '
        f'data-zh="查看详情" data-en="Learn More">查看详情</a>'
        if detail
        else ""
    )
    return f"""<div class="app-callout">
      <img class="app-callout-icon" src="{APP_ICON}" alt="Mahjong AI app icon" width="64" height="64" loading="lazy">
      <div class="app-callout-body">
        <p class="app-callout-name">Mahjong AI</p>
        <p class="app-callout-desc" data-zh="{attr(desc_zh)}" data-en="{attr(desc_en)}">{desc_zh}</p>
        <div class="cta-group">
          <a href="{store}" class="btn btn-store" target="_blank" rel="noopener"
             aria-label="在 App Store 下载 Mahjong AI">
            {APPLE_SVG}
            <span data-zh="{attr(btn_zh)}" data-en="{attr(btn_en)}">{btn_zh}</span>
          </a>{detail_link}
        </div>
      </div>
    </div>"""


def render_article(a: dict, lang: str) -> str:
    title_zh, title_en = a["title"]
    eyebrow_zh, eyebrow_en = a["eyebrow"]
    sum_zh, sum_en = a["summary"]
    desc_zh, desc_en = a["desc"]
    cat = CATEGORIES[a["cat"]]
    zh_url = f"{SITE}/articles/{a['slug']}.html"
    en_url = f"{SITE}/en/articles/{a['slug']}.html"
    url = zh_url if lang == "zh" else en_url

    title = bi_text(title_zh, title_en, lang)
    doc_title = f"{title_zh} | {title_en}" if lang == "zh" else title_en
    meta_desc = f"{desc_zh} | {desc_en}" if lang == "zh" else desc_en
    desc = bi_text(desc_zh, desc_en, lang)
    cat_label = cat[0] if lang == "zh" else cat[1]

    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "url": url,
        "datePublished": PUBLISHED,
        "dateModified": PUBLISHED,
        "inLanguage": "zh-Hans" if lang == "zh" else "en",
        "articleSection": cat_label,
        "author": {
            "@type": "Person",
            "name": "Yuhao Deng",
            "alternateName": "oBlank",
            "url": f"{SITE}/",
        },
        "publisher": {"@type": "Organization", "name": "Too Apps", "url": f"{SITE}/"},
        "isPartOf": {"@type": "WebSite", "name": "Too Apps", "url": f"{SITE}/"},
    }

    # Body: intro paragraphs, then sections
    body_parts = []
    for zh, en in a["intro"]:
        body_parts.append(f"\n      {bi(zh, en, lang, 'p')}\n")

    for sec in a["sections"]:
        h_zh, h_en = sec["h"]
        body_parts.append(f"\n      <h2 {bi_attr(h_zh, h_en, lang)}>{bi_text(h_zh, h_en, lang)}</h2>\n")
        for zh, en in sec["p"]:
            body_parts.append(f"\n      {bi(zh, en, lang, 'p')}\n")

    tip_zh, tip_en = a["tip"]
    body_parts.append(
        f"""
      <div class="tip-box">
        <p class="tip-label" {bi_attr("实战提示", "Practical Tip", lang)}>{bi_text("实战提示", "Practical Tip", lang)}</p>
        <p {bi_attr(tip_zh, tip_en, lang)}>{bi_text(tip_zh, tip_en, lang)}</p>
      </div>
"""
    )

    # Recommendation block (shared app pitch, tailored lead-in)
    if lang == "zh":
        # zh keeps both languages in data-zh/data-en for the no-JS fallback,
        # same as every other bilingual element on the page.
        lead = f"想把上面的内容变成真正的牌技？本文提到的思路，<a href='{APP_PAGE}'>Mahjong AI</a> 都能在实战中帮你落地。"
        lead_en = (
            f"Want to turn these ideas into real skill? <a href='{APP_PAGE}'>"
            "Mahjong AI</a> helps you apply them at the table."
        )
        lead_attr = f' data-zh="{attr(lead)}" data-en="{attr(lead_en)}"'
        rec_h = "推荐工具：Mahjong AI"
    else:
        lead = (
            "Want to turn these ideas into real skill? <a href='/en/apps/mahjong-ai.html'>"
            "Mahjong AI</a> helps you apply them at the table."
        )
        lead_attr, rec_h = "", "Recommended Tool: Mahjong AI"
    feats = "".join(
        f'\n        <li {bi_attr(f[0], f[1], lang)}>{bi_text(f[0], f[1], lang)}</li>'
        for f in APP["features"]
    )
    body_parts.append(
        f"""
      <h2 {bi_attr("推荐工具：Mahjong AI", "Recommended Tool: Mahjong AI", lang)}>{rec_h}</h2>

      <p{lead_attr}>{lead}</p>

      <ul>{feats}
      </ul>

      {app_callout(APP["cta_bottom_zh"], APP["cta_bottom_en"], "在 App Store 下载", "Download on App Store", lang)}
"""
    )

    for zh, en in a["concl"]:
        body_parts.append(f"\n      {bi(zh, en, lang, 'p')}\n")

    body = "".join(body_parts)

    if lang == "zh":
        html_attr, oglocale, oglocale_alt = 'lang="zh-Hans" data-lang="zh"', "zh_CN", "en_US"
        breadcrumb = f"""  <nav class="breadcrumb" aria-label="面包屑导航">
    <a href="/" data-zh="首页" data-en="Home">首页</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <a href="/articles/" data-zh="麻将文章" data-en="Mahjong Articles">麻将文章</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <span aria-current="page" data-zh="{attr(title_zh)}" data-en="{attr(title_en)}">{title_zh}</span>
  </nav>"""
        hero_eyebrow_attr = f' data-zh="{attr(eyebrow_zh)}" data-en="{attr(eyebrow_en)}"'
        hero_sum_attr = f' data-zh="{attr(sum_zh)}" data-en="{attr(sum_en)}"'
        hero_meta_attr = ' data-zh="作者：oBlank · 2026年11月" data-en="By Yuhao Deng · November 2026"'
        rss_link = '  <link rel="alternate" type="application/rss+xml" title="麻将文章 · Mahjong Articles" href="/feed.xml">\n'
    else:
        html_attr, oglocale, oglocale_alt = 'lang="en" data-lang="en"', "en_US", "zh_CN"
        breadcrumb = f"""  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="/en/">Home</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <a href="/en/articles/">Mahjong Articles</a>
    <span class="breadcrumb-sep" aria-hidden="true">/</span>
    <span aria-current="page">{title_en}</span>
  </nav>"""
        hero_eyebrow_attr = hero_sum_attr = hero_meta_attr = ""
        rss_link = ""

    return f"""<!DOCTYPE html>
<html {html_attr}>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!-- Primary Meta -->
  <title>{html.escape(doc_title)}</title>
  <meta name="description" content="{attr(meta_desc)}">
  <meta name="author" content="Yuhao Deng · oBlank">

  <!-- Canonical & hreflang -->
  <link rel="canonical" href="{url}">
{hreflang_block(zh_url, en_url)}{rss_link}
  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{attr(doc_title)}">
  <meta property="og:description" content="{attr(desc)}">
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:locale" content="{oglocale}">
  <meta property="og:locale:alternate" content="{oglocale_alt}">
  <meta property="og:site_name" content="Too Apps">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{attr(doc_title)}">
  <meta name="twitter:description" content="{attr(desc)}">
  <meta name="twitter:image" content="{OG_IMAGE}">

  <!-- Theme -->
  <meta name="theme-color" content="#FF9F0A">
  <link rel="icon" type="image/svg+xml" href="/assets/img/favicon.svg">

  <!-- Structured Data -->
  <script type="application/ld+json">
  {json.dumps(ld, ensure_ascii=False, indent=2)}
  </script>

  <link rel="stylesheet" href="/assets/css/site.css">
  {PAGE_STYLE}
</head>
<body>

<!-- ===================== HEADER ===================== -->
{header_nav(lang, zh_url)}

<!-- ===================== BREADCRUMB ===================== -->
<div class="container">
{breadcrumb}
</div>

<!-- ===================== ARTICLE HERO ===================== -->
<section class="article-hero" aria-labelledby="article-heading">
  <div class="container article-hero-inner">
    <p class="article-eyebrow"{hero_eyebrow_attr}>{bi_text(eyebrow_zh, eyebrow_en, lang)}</p>
    <h1 id="article-heading" class="article-hero-title">
      {bi(title_zh, title_en, lang)}
    </h1>
    <p class="article-hero-summary"{hero_sum_attr}>{bi_text(sum_zh, sum_en, lang)}</p>
    <p class="article-meta"{hero_meta_attr}>{bi_text("作者：oBlank · 2026年11月", "By Yuhao Deng · November 2026", lang)}</p>

    <!-- Top CTA -->
    {app_callout(APP["cta_top_zh"], APP["cta_top_en"], "免费下载", "Free Download", lang)}
  </div>
</section>

<!-- ===================== ARTICLE BODY ===================== -->
<main>
  <div class="article-layout">
    <article class="prose">{body}
    </article>
  </div>
</main>

<!-- ===================== FOOTER ===================== -->
{footer(lang, zh_url)}

<script src="/assets/js/site.js"></script>
</body>
</html>
"""


# ── Sitemap ───────────────────────────────────────────────────────────────
# Every page that has an English twin is listed twice (zh + en) and both
# entries carry reciprocal hreflang links, which is what tells Google the two
# URLs are translations of one another rather than duplicates.
# (zh_path, en_path, lastmod, priority, changefreq)
PAGE_PAIRS = [
    ("/", "/en/", "2026-10-08", "1.0", "weekly"),
    ("/articles/", "/en/articles/", PUBLISHED, "0.7", "weekly"),
    ("/apps/noteit.html", "/en/apps/noteit.html", "2026-06-23", "0.8", "monthly"),
    ("/apps/rss-reader.html", "/en/apps/rss-reader.html", "2026-06-23", "0.8", "monthly"),
    ("/apps/mahjong-ai.html", "/en/apps/mahjong-ai.html", "2026-06-23", "0.8", "monthly"),
    ("/apps/fitpretty.html", "/en/apps/fitpretty.html", "2026-06-23", "0.8", "monthly"),
    ("/apps/photometa.html", "/en/apps/photometa.html", "2026-10-08", "0.8", "monthly"),
    ("/articles/ai-journal-app-for-reflection.html", "/en/articles/ai-journal-app-for-reflection.html", "2026-06-24", "0.7", "weekly"),
    ("/articles/rss-reader-for-information-overload.html", "/en/articles/rss-reader-for-information-overload.html", "2026-06-24", "0.7", "weekly"),
    ("/articles/mahjong-assistant-practice-guide.html", "/en/articles/mahjong-assistant-practice-guide.html", "2026-06-24", "0.7", "weekly"),
    ("/articles/fitness-app-for-body-transformation.html", "/en/articles/fitness-app-for-body-transformation.html", "2026-06-24", "0.7", "weekly"),
]

# Pages with no English twin — emitted once, without hreflang.
# (path, lastmod, priority, changefreq)
SOLO_URLS = [
    ("/privacy/", "2026-06-23", "0.4", "yearly"),
    ("/support/", "2026-06-23", "0.5", "monthly"),
]


def main() -> None:
    ARTICLES_DIR.mkdir(exist_ok=True)
    EN_ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    seen = set()
    for a in ALL_ARTICLES:
        slug = a["slug"]
        if slug in seen:
            raise SystemExit(f"duplicate slug: {slug}")
        seen.add(slug)
        # Same source data, two indexable documents: the Chinese page at
        # /articles/<slug>.html and its English twin at /en/articles/<slug>.html.
        (ARTICLES_DIR / f"{slug}.html").write_text(render_article(a, "zh"), encoding="utf-8")
        (EN_ARTICLES_DIR / f"{slug}.html").write_text(render_article(a, "en"), encoding="utf-8")

    # The combined hub + sitemap + feed span every article set, so they are
    # owned by site_build and rebuilt from all sets here.
    import site_build

    site_build.write_all()

    print(f"generated {len(ALL_ARTICLES)} mahjong articles x2 languages + shared hub/sitemap/feed")


if __name__ == "__main__":
    main()
