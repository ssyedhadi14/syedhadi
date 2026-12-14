#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-14
# Purpose: Stricter SEO and AEO checks that audit_seo_geo.py does not cover (duplicates, broken links,
#          Open Graph completeness, schema depth, dates, image hygiene, sitemap hygiene).
# Owner: Syed Hadi
# Usage: python3 build/audit_deep.py [--verbose]
import glob, json, os, re, sys
from collections import Counter, defaultdict
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = "https://syedcreates.com"
V = "--verbose" in sys.argv


def slug_of(p):
    s = os.path.relpath(p, SITE)[:-5].replace(os.sep, "/")
    return "" if s == "index" else s


def exists_path(path):
    path = path.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return True
    p = path.lstrip("/")
    cands = [p, p + ".html", p.rstrip("/") + "/index.html", p.removesuffix(".html") + ".html"]
    return any(os.path.exists(os.path.join(SITE, c)) for c in cands)


redirect_src = set()
rf = os.path.join(SITE, "_redirects")
if os.path.exists(rf):
    for line in open(rf):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            redirect_src.add(parts[0].rstrip("/"))
fn_prefixes = ["/api/"]


def walk(d):
    st = [d]
    while st:
        x = st.pop()
        if isinstance(x, dict):
            yield x
            st += list(x.values())
        elif isinstance(x, list):
            st += x


issues = defaultdict(list)
titles, descs = defaultdict(list), defaultdict(list)
indexable = set()
files = sorted(glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True))
for f in files:
    s = slug_of(f)
    if s.startswith("x-") or "/x-" in s:
        continue
    h = open(f, encoding="utf-8", errors="ignore").read()
    soup = BeautifulSoup(h, "html.parser")
    rob = soup.find("meta", attrs={"name": "robots"})
    noindex = rob and "noindex" in (rob.get("content") or "")
    if not noindex:
        indexable.add(s)
    add = lambda m: issues[m].append(s or "index")
    html = soup.find("html")
    if not html or not html.get("lang"):
        add("no html lang")
    if noindex:
        continue
    t = (soup.title.string or "").strip() if soup.title else ""
    md = soup.find("meta", attrs={"name": "description"})
    d = (md.get("content") or "").strip() if md else ""
    titles[t].append(s or "index")
    descs[d].append(s or "index")
    for prop in ["og:title", "og:description", "og:url", "og:image", "og:type"]:
        if not soup.find("meta", property=prop):
            add(f"missing {prop}")
    if not soup.find("meta", attrs={"name": "twitter:card"}):
        add("missing twitter:card")
    ogi = soup.find("meta", property="og:image")
    if ogi and ogi.get("content", "").startswith(BASE) and not exists_path(ogi["content"][len(BASE):]):
        add("og:image file missing")
    ogu = soup.find("meta", property="og:url")
    can = soup.find("link", rel="canonical")
    if ogu and can and ogu.get("content") != can.get("href"):
        add("og:url != canonical")
    # schema
    blocks = []
    for sc in soup.find_all("script", type="application/ld+json"):
        try:
            blocks.append(json.loads(sc.string or ""))
        except Exception:
            add("invalid JSON-LD")
    nodes = [n for b in blocks for n in walk(b)]
    types = Counter()
    for n in nodes:
        t_ = n.get("@type")
        for x in (t_ if isinstance(t_, list) else [t_] if t_ else []):
            types[x] += 1
    if s and "BreadcrumbList" not in types:
        add("no BreadcrumbList")
    if not s:
        for need in ["Person", "WebSite"]:
            if need not in types:
                add(f"home missing {need}")
    for n in nodes:
        if n.get("@type") in ("Article", "BlogPosting", "NewsArticle", "TechArticle"):
            for k in ["datePublished", "dateModified", "author", "headline", "image"]:
                if k not in n:
                    add(f"Article missing {k}")
        if n.get("@type") == "Person" and "@id" not in n and "sameAs" not in n and "name" in n and len(n) > 3:
            add("Person without sameAs/@id")
        if n.get("@type") == "FAQPage":
            qs = n.get("mainEntity") or []
            if isinstance(qs, dict):
                qs = [qs]
            for q in qs:
                a = (q.get("acceptedAnswer") or {}).get("text", "")
                if not a:
                    add("FAQ question without answer")
            # FAQ visible on page?
            vis = soup.get_text(" ", strip=True)
            for q in qs[:3]:
                if q.get("name") and q["name"][:40] not in vis:
                    add("FAQ schema question not visible on page")
                    break
    # images
    for im in soup.find_all("img"):
        if im.get("alt") is None:
            add("img without alt")
        if not (im.get("width") and im.get("height")):
            add("img without width/height (CLS)")
            break
    # links
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(BASE):
            href = href[len(BASE):] or "/"
        if not href.startswith("/") or href.startswith("//"):
            continue
        p = href.split("#")[0].split("?")[0]
        if any(p.startswith(x) for x in fn_prefixes) or p.rstrip("/") in redirect_src or p == "":
            continue
        if not exists_path(p):
            issues["broken internal link"].append(f"{s or 'index'} -> {p}")
    h1 = soup.find_all("h1")
    if h1 and len(h1[0].get_text(strip=True)) < 10:
        add("very short H1")

for t, ss in titles.items():
    if len(ss) > 1:
        issues["duplicate title"].append(f"{t[:60]!r}: {ss}")
for d, ss in descs.items():
    if d and len(ss) > 1:
        issues["duplicate description"].append(f"{d[:60]!r}: {ss}")

sm = open(os.path.join(SITE, "sitemap.xml")).read()
locs = re.findall(r"<loc>([^<]+)</loc>", sm)
for loc in locs:
    p = loc[len(BASE):].strip("/")
    if p not in indexable:
        issues["sitemap url not an indexable page"].append(loc)
missing = indexable - {l[len(BASE):].strip("/") for l in locs}
for m in sorted(missing):
    issues["indexable page not in sitemap"].append(m or "/")
if len(set(re.findall(r"<lastmod>([^<]+)</lastmod>", sm))) <= 2:
    issues["sitemap lastmod all identical (weak freshness signal)"].append(str(set(re.findall(r'<lastmod>([^<]+)</lastmod>', sm))))

print(f"html files {len(files)}  indexable {len(indexable)}  sitemap urls {len(locs)}")
for k, v in sorted(issues.items(), key=lambda kv: -len(kv[1])):
    print(f"{len(v):4d}  {k}")
    if V:
        for x in v[:15]:
            print("        ", x)
