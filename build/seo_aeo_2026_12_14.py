#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-14
# Purpose: Sitewide SEO and AEO schema consistency pass. Idempotent.
#   1. WebPage.dateModified matches the page's BlogPosting/Article dateModified (one freshness signal, not two).
#   2. /thirtydays series hub: each hasPart BlogPosting carries image, dates and author, read from the post itself,
#      so the hub validates as complete Article items in rich result tests.
#   3. /parents: the visible question heading matches its FAQPage question word for word.
#   4. Sitemap <lastmod> moves to today for every page this script changed.
# Owner: Syed Hadi
# Usage: python3 build/seo_aeo_2026_12_14.py
import datetime, glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = "https://syedcreates.com"
TODAY = datetime.date.today().isoformat()
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
ARTICLE = {"BlogPosting", "Article", "TechArticle", "NewsArticle"}


def url_of(path):
    s = os.path.relpath(path, SITE)[:-5].replace(os.sep, "/")
    return BASE + "/" if s == "index" else f"{BASE}/{s}"


def graph(d):
    return d.get("@graph", [d]) if isinstance(d, dict) else d


def is_type(n, types):
    t = n.get("@type") if isinstance(n, dict) else None
    return any(x in types for x in (t if isinstance(t, list) else [t]))


def dump(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


changed = set()


# 1. align WebPage.dateModified with the article's
def fix_dates(h):
    def rep(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        g = graph(d)
        wp = [n for n in g if is_type(n, {"WebPage"})]
        ar = [n for n in g if is_type(n, ARTICLE)]
        if not (wp and ar and ar[0].get("dateModified")):
            return m.group(0)
        mod = max(ar[0]["dateModified"], wp[0].get("dateModified", ""))
        if wp[0].get("dateModified") == mod and ar[0]["dateModified"] == mod:
            return m.group(0)
        wp[0]["dateModified"] = ar[0]["dateModified"] = mod
        return m.group(1) + dump(d) + m.group(3)
    return LD.sub(rep, h)


for f in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    h = open(f, encoding="utf-8").read()
    n = fix_dates(h)
    if n != h:
        open(f, "w", encoding="utf-8").write(n)
        changed.add(url_of(f))

# 2. enrich the series hub
posts = {}
for f in glob.glob(os.path.join(SITE, "thirtydays", "*.html")):
    for m in LD.finditer(open(f, encoding="utf-8").read()):
        try:
            for n in graph(json.loads(m.group(2))):
                if is_type(n, {"BlogPosting"}):
                    posts[n["@id"]] = n
        except Exception:
            pass
hub = os.path.join(SITE, "thirtydays.html")
h = open(hub, encoding="utf-8").read()


def rep_hub(m):
    try:
        d = json.loads(m.group(2))
    except Exception:
        return m.group(0)
    hit = False
    for n in graph(d):
        if is_type(n, {"CreativeWorkSeries"}):
            for part in n.get("hasPart", []):
                src = posts.get(part.get("@id"))
                if not src:
                    continue
                part.pop("keywords", None)  # stray series keywords on day 1, belongs on the series itself
                for k in ("image", "datePublished", "dateModified", "description"):
                    if src.get(k):
                        part[k] = src[k]
                part["author"] = {"@id": BASE + "/#person"}
                hit = True
    return m.group(1) + dump(d) + m.group(3) if hit else m.group(0)


n = LD.sub(rep_hub, h)
if n != h:
    open(hub, "w", encoding="utf-8").write(n)
    changed.add(BASE + "/thirtydays")

# 3. parents: visible heading = FAQ question
p = os.path.join(SITE, "parents.html")
h = open(p, encoding="utf-8").read()
n = h.replace(">What should you ask them <span", ">What should you ask your parents <span")
if n != h:
    open(p, "w", encoding="utf-8").write(n)
    changed.add(BASE + "/parents")

# 4. sitemap lastmod
sm = os.path.join(SITE, "sitemap.xml")
x = open(sm, encoding="utf-8").read()
for u in changed:
    x = re.sub(rf"(<loc>{re.escape(u)}/?</loc><lastmod>)[^<]+", lambda m: m.group(1) + TODAY, x)
open(sm, "w", encoding="utf-8").write(x)

print(f"pages changed: {len(changed)}")
for u in sorted(changed):
    print("  ", u)
