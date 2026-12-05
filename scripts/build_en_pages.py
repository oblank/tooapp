#!/usr/bin/env python3
"""Build English (/en/) twins of the hand-written bilingual pages.

The 100 generated mahjong articles get their English versions directly from
``generate_mahjong_articles.py``. This script covers the pages that are
hand-authored and have no generator: the homepage, the five app pages and four
hand-written articles. Each of those already carries ``data-zh``/``data-en``
text pairs, so its English twin is a mechanical transform:

  * the ``data-en`` text becomes the visible text (data-zh/data-en dropped),
  * ``<html lang>`` becomes ``en``,
  * ``<head>`` metadata is rewritten to a self-canonical English page,
  * internal links are pointed at ``/en/…``,
  * the language toggle becomes a link back to the Chinese page.

Run it *after* ``generate_mahjong_articles.py``.

Usage:
    python3 scripts/build_en_pages.py
"""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://tooapp.com"

# Void elements have no end tag and must never be pushed onto the open stack.
VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

# Paths that exist only in Chinese. Links to them stay unprefixed so the English
# pages never point at a non-existent /en/ twin.
NO_EN_TWIN = ("/privacy/", "/support/")

# src (Chinese page) → English twin, with the English <title> and meta
# description (the hand-written heads carry Chinese-first text, so we set the
# English metadata explicitly rather than derive it).
PAGES = [
    dict(src="index.html", dst="en/index.html", zh="/", en="/en/",
         title="Too Apps · Indie Apps by Yuhao Deng",
         desc="Carefully crafted iOS & macOS indie apps by Yuhao Deng. Download on the App Store."),
    dict(src="apps/mahjong-ai.html", dst="en/apps/mahjong-ai.html",
         zh="/apps/mahjong-ai.html", en="/en/apps/mahjong-ai.html",
         title="Mahjong AI — Mahjong AI Assistant App",
         desc="AI-powered mahjong assistant that analyzes your tiles in real time to level up your game."),
    dict(src="apps/noteit.html", dst="en/apps/noteit.html",
         zh="/apps/noteit.html", en="/en/apps/noteit.html",
         title="Noteit — AI Journal & Notes App",
         desc="AI-powered journal and notes app to capture thoughts and revisit memories. For iOS & macOS."),
    dict(src="apps/rss-reader.html", dst="en/apps/rss-reader.html",
         zh="/apps/rss-reader.html", en="/en/apps/rss-reader.html",
         title="知了 — Smart RSS Reader App",
         desc="Smart RSS reader with AI summaries to aggregate the best global content efficiently. Goodbye, information overload.",
         ld_name="Zhile RSS Reader"),
    dict(src="apps/fitpretty.html", dst="en/apps/fitpretty.html",
         zh="/apps/fitpretty.html", en="/en/apps/fitpretty.html",
         title="FitPretty — FIT Data Beautifier App",
         desc="Beautify .fit workout files from Garmin and other devices, then generate polished share images on iOS."),
    dict(src="apps/photometa.html", dst="en/apps/photometa.html",
         zh="/apps/photometa.html", en="/en/apps/photometa.html",
         title="片语 PhotoMeta — Photo EXIF Frame & Caption App",
         desc="PhotoMeta turns EXIF metadata and your words into beautifully framed photo cards on iOS and macOS.",
         ld_name="PhotoMeta"),
    dict(src="articles/ai-journal-app-for-reflection.html",
         dst="en/articles/ai-journal-app-for-reflection.html",
         zh="/articles/ai-journal-app-for-reflection.html",
         en="/en/articles/ai-journal-app-for-reflection.html",
         title="How an AI Journal App Supports Daily Reflection",
         desc="Struggling to journal consistently? Learn how an AI journal app like Noteit uses smart prompts and auto-summaries to build a lasting reflection habit."),
    dict(src="articles/rss-reader-for-information-overload.html",
         dst="en/articles/rss-reader-for-information-overload.html",
         zh="/articles/rss-reader-for-information-overload.html",
         en="/en/articles/rss-reader-for-information-overload.html",
         title="How an RSS Reader Beats Information Overload",
         desc="Drowning in push notifications? Learn how RSS aggregation and AI summaries help you reclaim control over information. Try 知了 RSS Reader."),
    dict(src="articles/fitness-app-for-body-transformation.html",
         dst="en/articles/fitness-app-for-body-transformation.html",
         zh="/articles/fitness-app-for-body-transformation.html",
         en="/en/articles/fitness-app-for-body-transformation.html",
         title="FIT Workout Visual Guide | FitPretty",
         desc="Learn how to turn .fit workout files into polished share visuals with a practical workflow using FitPretty."),
    dict(src="articles/mahjong-assistant-practice-guide.html",
         dst="en/articles/mahjong-assistant-practice-guide.html",
         zh="/articles/mahjong-assistant-practice-guide.html",
         en="/en/articles/mahjong-assistant-practice-guide.html",
         title="Mahjong AI Assistant Practice Guide",
         desc="Want to improve your mahjong game? Learn how AI tile analysis and real-time suggestions accelerate your progress. Try Mahjong AI."),
]


def rewrite_href(href: str) -> str:
    """Point a Chinese in-site link at its /en/ twin; leave the rest untouched."""
    if not href:
        return href
    if href.startswith(("http://", "https://", "mailto:", "#", "//")):
        return href
    if href.startswith("/assets/") or href.startswith("/feed.xml"):
        return href
    if href.startswith("/en/"):
        return href
    if any(href.startswith(p) for p in NO_EN_TWIN):
        return href
    if href == "/":
        return "/en/"
    if href.startswith("/"):
        return "/en" + href
    return href


# ── App Store localization ──────────────────────────────────────────────
# English twins point at the US storefront; the Chinese pages keep /cn/. App
# slugs differ per storefront (Noteit, PhotoMeta, …), so app links are mapped
# by their numeric id rather than by swapping the /cn/ prefix. A single regex
# pass over the finished document handles both <a href> and the JSON-LD
# downloadUrl, which lives inside a raw <script> block that the parser skips.
US_STORE = {
    "1659178001": "https://apps.apple.com/us/app/noteit-ai-journal-notes-diary/id1659178001",
    "1525056652": "https://apps.apple.com/us/app/"
                  "%E7%9F%A5%E4%BA%86-rss%E6%99%BA%E8%83%BD%E8%81%9A%E5%90%88%E9%98%85%E8%AF%BB/id1525056652",
    "6758575182": "https://apps.apple.com/us/app/mahjong-ai-mahjong-assistant/id6758575182",
    "6654895919": "https://apps.apple.com/us/app/fitpretty/id6654895919",
    "6809475233": "https://apps.apple.com/us/app/photometa-photo-cards/id6809475233",
}
STORE_URL_RE = re.compile(
    r"https://apps\.apple\.com/cn/(?:developer/[^\"'\s<>]+|app/[^\"'\s<>]+)"
)


def us_store_url(url: str) -> str:
    """US twin of an App Store /cn/ URL; any other URL is returned unchanged."""
    if url.startswith("https://apps.apple.com/cn/developer/"):
        return "https://apps.apple.com/us/" + url[len("https://apps.apple.com/cn/"):]
    m = re.match(r"https://apps\.apple\.com/cn/app/(?:[^/]+/)?id(\d+)", url)
    if m and m.group(1) in US_STORE:
        return US_STORE[m.group(1)] + url[m.end():]  # keep any ?uo=4 tail
    return url


# ── Attribute translation ───────────────────────────────────────────────
# aria-label/alt/title carry no data-en twin, so English pages need an
# explicit map. Brand names (知了, 片语) stay verbatim — they are the apps'
# Chinese store names, kept in English copy by choice.
HAN = re.compile(r"[\u4e00-\u9fff]")

ATTR_EXACT = {
    "主导航": "Main navigation",
    "页脚导航": "Footer navigation",
    "面包屑导航": "Breadcrumb",
    "Too Apps 首页": "Too Apps home",
    "麻将文章 · Mahjong Articles": "Mahjong Articles",
    "文章 · Articles": "Articles",
}

ATTR_PATTERNS = [
    (re.compile(r"^在 App Store 下载\s*(.+)$"), r"Download \1 on the App Store"),
    (re.compile(r"^在 App Store 查看全部应用$"), "View all apps on the App Store"),
    (re.compile(r"^扫码下载\s*(.+)$"), r"Scan to download \1"),
    # 应用详情 must be tried before the bare 详情 pattern.
    (re.compile(r"^查看\s*(.+?)\s*应用详情$"), r"View \1 app details"),
    (re.compile(r"^查看\s*(.+?)\s*详情$"), r"View \1 details"),
]


def translate_attr(key: str, value):
    """English replacement for a Chinese aria-label/alt/title, or value as-is."""
    if value is None or key not in ("aria-label", "alt", "title", "placeholder"):
        return value
    if not HAN.search(value):
        return value
    if value in ATTR_EXACT:
        return ATTR_EXACT[value]
    for pat, repl in ATTR_PATTERNS:
        if pat.match(value):
            return pat.sub(repl, value)
    return value


class EnPage(HTMLParser):
    """Rewrite one bilingual Chinese page into its English twin."""

    def __init__(self, zh_url: str, en_url: str, title: str, desc: str):
        super().__init__(convert_charrefs=True)
        self.zh_url, self.en_url, self.title, self.desc = zh_url, en_url, title, desc
        self.out: list[str] = []
        self.stack: list[dict] = []
        self.raw_depth = 0  # >0 while inside <script>/<style> (emit verbatim)

    # -- element rewriting ------------------------------------------------
    def _start(self, tag: str, attrs: list) -> None:
        # Translate Chinese-only attribute strings (aria-label/alt/title) before
        # the tag-specific rewrites below, so a rewritten value still wins.
        attrs = [(k, translate_attr(k, v)) for k, v in attrs]
        d = dict(attrs)
        if tag == "html":
            attrs = [(k, "en" if k in ("lang", "data-lang") else v) for k, v in attrs]
        elif tag == "a" and "href" in d:
            new = rewrite_href(d["href"])
            attrs = [(k, new if k == "href" else v) for k, v in attrs]
        elif tag == "link":
            rel, hl = d.get("rel"), d.get("hreflang")
            if rel == "canonical":
                attrs = [(k, self.en_url if k == "href" else v) for k, v in attrs]
            elif rel == "alternate" and hl:
                target = self.zh_url if hl in ("zh-Hans", "x-default") else self.en_url
                attrs = [(k, target if k == "href" else v) for k, v in attrs]
        elif tag == "meta":
            prop, name = d.get("property"), d.get("name")
            val = None
            if name == "description":
                val = self.desc
            elif prop == "og:title" or name == "twitter:title":
                val = self.title
            elif prop == "og:description" or name == "twitter:description":
                val = self.desc
            elif prop == "og:url":
                val = self.en_url
            elif prop == "og:locale":
                val = "en_US"
            elif prop == "og:locale:alternate":
                val = "zh_CN"
            if val is not None:
                attrs = [(k, val if k == "content" else v) for k, v in attrs]

        # Clickable app cards navigate via a data attribute, not an <a href>.
        if "data-detail-href" in d:
            new = rewrite_href(d["data-detail-href"])
            attrs = [(k, new if k == "data-detail-href" else v) for k, v in attrs]

        # data-zh/data-en are pointless on an English-only page — drop them.
        attrs = [(k, v) for k, v in attrs if k not in ("data-zh", "data-en")]
        rendered = "".join(
            f' {k}' if v is None else f' {k}="{html.escape(str(v), quote=True)}"'
            for k, v in attrs
        )
        self.out.append(f"<{tag}{rendered}>")

    def handle_starttag(self, tag, attrs):
        for f in self.stack:
            f["has_child"] = True
        self._start(tag, attrs)
        if tag in ("script", "style"):
            self.raw_depth += 1
        if tag in VOID:
            return
        self.stack.append({
            "tag": tag, "data_en": dict(attrs).get("data-en"),
            "has_child": False, "start_len": len(self.out),
        })

    def handle_startendtag(self, tag, attrs):
        for f in self.stack:
            f["has_child"] = True
        self._start(tag, attrs)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.raw_depth:
            self.raw_depth -= 1
        if tag in VOID:
            return
        f = self.stack.pop()
        # Elements carrying data-en are replaced by their English value. A leaf
        # element's buffered text is pure Chinese, so it is dropped wholesale. An
        # element with children (e.g. a <p> holding an inline <a>) has an English
        # value that itself embeds markup, so the whole Chinese subtree is
        # replaced by that markup — rendered through this same parser so the
        # embedded links also point at their /en/ twins.
        if f["data_en"] is not None:
            if not f["has_child"]:
                del self.out[f["start_len"]:]
                self.out.append(html.escape(f["data_en"], quote=False))
            elif "<" in f["data_en"]:
                del self.out[f["start_len"]:]
                self.out.append(self._render_snippet(f["data_en"]))
        self.out.append(f"</{tag}>")

    def _render_snippet(self, snippet: str) -> str:
        """Render an English data-en value that contains inline markup."""
        sub = EnPage("", "", "", "")
        sub.feed(snippet)
        sub.close()
        return "".join(sub.out)

    def handle_data(self, data):
        self.out.append(data if self.raw_depth else html.escape(data, quote=False))

    def handle_decl(self, decl):
        self.out.append(f"<!{decl}>")

    def handle_comment(self, data):
        self.out.append(f"<!--{data}-->")

    def result(self) -> str:
        return "".join(self.out)


TOGGLE_RE = re.compile(r'<button class="lang-toggle".*?</button>', re.DOTALL)
TITLE_RE = re.compile(r"<title>.*?</title>", re.DOTALL)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


def build_page(page: dict) -> str:
    src = (ROOT / page["src"]).read_text(encoding="utf-8")
    zh_url, en_url = SITE + page["zh"], SITE + page["en"]

    # The toggle and <title> are swapped before parsing: the toggle by markup
    # (identical across pages), the title because its Chinese-first text has no
    # data-en source to transform.
    src = TOGGLE_RE.sub(
        f'<a class="lang-toggle" href="{zh_url}" hreflang="zh-Hans" '
        f'aria-label="切换到中文 / Switch to Chinese"><span>中文</span></a>',
        src,
    )
    src = TITLE_RE.sub(f"<title>{html.escape(page['title'], quote=False)}</title>", src, count=1)

    parser = EnPage(zh_url, en_url, page["title"], page["desc"])
    parser.feed(src)
    parser.close()
    doc = parser.result()

    # Store links in the English twin go to the US storefront (covers the <a>
    # buttons and the JSON-LD downloadUrl alike).
    doc = STORE_URL_RE.sub(lambda m: us_store_url(m.group(0)), doc)

    # JSON-LD: flip the language, repoint the page's own url at the /en/ twin,
    # and replace any still-Chinese headline/description (and the app name, when
    # the page supplies an English one) so structured data matches the page.
    def localize(enval: str):
        def repl(m: re.Match) -> str:
            if not HAN.search(m.group("val")):
                return m.group(0)
            return f'"{m.group("field")}": {json.dumps(enval, ensure_ascii=False)}'
        return repl

    def fix_ld(m: re.Match) -> str:
        block = m.group(1)
        block = block.replace('"inLanguage": "zh-Hans"', '"inLanguage": "en"')
        block = block.replace(zh_url, en_url)
        block = re.sub(r'"(?P<field>headline)":\s*(?P<val>"[^"]*")',
                       localize(page["title"]), block)
        block = re.sub(r'"(?P<field>description)":\s*(?P<val>"[^"]*")',
                       localize(page["desc"]), block)
        if page.get("ld_name"):
            block = re.sub(r'"(?P<field>name)":\s*(?P<val>"[^"]*")',
                           localize(page["ld_name"]), block)
        return f'<script type="application/ld+json">{block}</script>'

    return LD_RE.sub(fix_ld, doc)


def patch_zh_hreflang(page: dict) -> None:
    """Point the Chinese page's hreflang="en" at its twin.

    These hand-written pages currently declare hreflang="en" at their own URL
    (a placeholder). Google needs the pair to point at each other, so the
    English link must reference the real /en/ URL. Idempotent: once patched the
    old self-reference is gone and a re-run is a no-op.
    """
    src_path = ROOT / page["src"]
    text = src_path.read_text(encoding="utf-8")
    zh_url, en_url = SITE + page["zh"], SITE + page["en"]
    patched = text.replace(
        f'<link rel="alternate" hreflang="en" href="{zh_url}">',
        f'<link rel="alternate" hreflang="en" href="{en_url}">',
    )
    if patched != text:
        src_path.write_text(patched, encoding="utf-8")


def main() -> None:
    for page in PAGES:
        patch_zh_hreflang(page)
        dst = ROOT / page["dst"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        doc = build_page(page)
        if "data-zh" in doc or "data-en" in doc:
            raise SystemExit(f"{page['dst']}: residual data-zh/data-en left behind")
        dst.write_text(doc, encoding="utf-8")
    print(f"built {len(PAGES)} English hand-written pages")


if __name__ == "__main__":
    main()
