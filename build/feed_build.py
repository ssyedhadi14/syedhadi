#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-11
# Purpose: Build site/feed.xml (RSS 2.0) from the article pages in site/, newest first, so feed readers, Bing,
#          Perplexity and aggregators pick up new posts without waiting for a crawl. Articles are pages whose
#          JSON-LD has an Article, BlogPosting, NewsArticle or TechArticle node with a datePublished. Noindex
#          pages, the /thirtydays series (one shared publish date, days published ahead) and Pipeline Notes posts
#          still scheduled in functions/_middleware.js are left out. Also makes sure every indexable page links
#          the feed from its <head> (rel="alternate"), so a page rebuild cannot silently drop it.
# Owner: Syed Hadi
# Usage: python3 build/feed_build.py   (run after adding or editing an article, next to build/llms_build.py)
import datetime
import email.utils
import glob
import html as htmllib
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
BASE = "https://syedcreates.com"
LIMIT = 50
FEED_LINK = f'<link rel="alternate" type="application/rss+xml" title="Syed Hadi, latest articles" href="{BASE}/feed.xml">'
ART_TYPES = {"Article", "BlogPosting", "NewsArticle", "TechArticle"}


def scheduled():
    """Slugs whose go-live time in the middleware is still in the future."""
    try:
        mw = open(os.path.join(ROOT, "functions", "_middleware.js"), encoding="utf-8").read()
    except OSError:
        return set()
    now = datetime.datetime.now(datetime.timezone.utc)
    out = set()
    for slug, when in re.findall(r'"([a-z0-9-]+)":\s*"(\d{4}-\d\d-\d\dT[\d:]+Z)"', mw):
        if datetime.datetime.fromisoformat(when.replace("Z", "+00:00")) > now:
            out.add(slug)
    return out


def meta(h, name):
    m = re.search(r'<meta[^>]+(?:name|property)=["\']%s["\'][^>]*content=["\']([^"\']*)' % re.escape(name), h, re.I)
    return htmllib.unescape(m.group(1)) if m else ""


def articles():
    hidden = scheduled()
    items = []
    for f in sorted(glob.glob(os.path.join(SITE, "*.html"))):
        slug = os.path.basename(f)[:-5]
        h = open(f, encoding="utf-8").read()
        if slug in hidden or re.search(r'name=["\']robots["\'][^>]*noindex', h, re.I):
            continue
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                d = json.loads(block)
            except ValueError:
                continue
            for n in d.get("@graph", [d]):
                types = n.get("@type")
                types = set(types if isinstance(types, list) else [types])
                if types & ART_TYPES and n.get("datePublished"):
                    title = n.get("headline") or re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", h, re.S).group(1))
                    items.append({
                        "slug": slug, "title": htmllib.unescape(title).strip(),
                        "desc": meta(h, "description") or n.get("description", ""),
                        "date": n["datePublished"][:10], "image": meta(h, "og:image"),
                    })
                    break
            else:
                continue
            break
    items.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
    return items[:LIMIT]


def rfc822(day):
    dt = datetime.datetime.fromisoformat(day).replace(hour=9, tzinfo=datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
    return email.utils.format_datetime(dt)


def esc(s):
    return htmllib.escape(s, quote=False)


def build():
    items = articles()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">',
           "<channel>",
           "<title>Syed Hadi: GTM, growth, money and careers</title>",
           f"<link>{BASE}/</link>",
           f'<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>',
           "<description>Articles by Syed Hadi on go to market, product marketing, partnerships, AEO and SEO, "
           "personal finance and careers, with the calculators behind them.</description>",
           "<language>en-IN</language>",
           f"<lastBuildDate>{rfc822(items[0]['date']) if items else ''}</lastBuildDate>",
           f"<image><url>{BASE}/img/avatar.webp</url><title>Syed Hadi</title><link>{BASE}/</link></image>"]
    for it in items:
        url = f"{BASE}/{it['slug']}"
        out += ["<item>", f"<title>{esc(it['title'])}</title>", f"<link>{url}</link>",
                f'<guid isPermaLink="true">{url}</guid>', f"<pubDate>{rfc822(it['date'])}</pubDate>",
                "<author>ssyedhadi14@gmail.com (Syed Hadi)</author>",
                f"<description>{esc(it['desc'])}</description>"]
        if it["image"]:
            out.append(f'<media:content url="{esc(it["image"])}" medium="image"/>')
        out.append("</item>")
    out += ["</channel>", "</rss>", ""]
    open(os.path.join(SITE, "feed.xml"), "w", encoding="utf-8").write("\n".join(out))
    return len(items)


def link_feed_everywhere():
    changed = 0
    for f in glob.glob(os.path.join(SITE, "*.html")) + glob.glob(os.path.join(SITE, "thirtydays", "*.html")):
        h = open(f, encoding="utf-8").read()
        if 'type="application/rss+xml"' in h or re.search(r'name=["\']robots["\'][^>]*noindex', h, re.I):
            continue
        m = re.search(r'<link rel="canonical"[^>]*>', h)
        if not m:
            continue
        h = h[:m.end()] + "\n" + FEED_LINK + h[m.end():]
        open(f, "w", encoding="utf-8").write(h)
        changed += 1
    return changed


if __name__ == "__main__":
    n = build()
    c = link_feed_everywhere()
    print(f"feed.xml: {n} articles; feed link added to {c} pages")
