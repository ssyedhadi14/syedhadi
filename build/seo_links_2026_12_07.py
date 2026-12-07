#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-07
# Purpose: Sitewide keyword placement, AEO and internal linking pass for syedcreates.com, driven by build/keyword_map.py.
#            1. Contextual in-body links: the first natural mention of another page's anchor phrase becomes a link
#               (same or adjacent topic cluster only, one link per paragraph, capped per page).
#            2. A "Keep reading" block of related pages on every content page, favouring pages with few inbound links.
#            3. A keyword line inside the H1 where the visible headline is a tagline without the primary keyword.
#            4. Answer first FAQ sections plus FAQPage JSON-LD for articles and case studies (build/faq_2026_12_07.py).
#            5. keywords on the page's Article or WebPage schema, dateModified and sitemap lastmod for changed pages.
#          Pages scheduled for later (functions/_middleware.js) are never used as link targets until they are live,
#          so re-run this script after each scheduled post goes live, and after adding any new page.
#          Idempotent: every injection is marked (class "il", data-il, id="il-faq") and removed before re-applying.
# Owner: Syed Hadi
# Usage: python3 build/seo_links_2026_12_07.py [--today YYYY-MM-DD]
import datetime
import glob
import html as htmllib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keyword_map import KW, CLUSTERS, NO_INJECT, NO_TARGET  # noqa: E402
from faq_2026_12_07 import FAQS  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
TODAY = sys.argv[sys.argv.index("--today") + 1] if "--today" in sys.argv else datetime.date.today().isoformat()

ADJ = {
    "seo": ["aeo", "funnel", "tools", "services"],
    "aeo": ["seo", "funnel", "tools", "services", "proof"],
    "funnel": ["seo", "aeo", "gtm", "services", "tools"],
    "cloudsec": ["aisec", "proof"],
    "aisec": ["cloudsec", "proof"],
    "gtm": ["pmm", "partner", "content", "proof", "services", "tools", "funnel"],
    "pmm": ["gtm", "content", "proof", "services", "career"],
    "partner": ["gtm", "proof", "services", "tools"],
    "content": ["gtm", "pmm", "funnel", "seo", "proof"],
    "finance": ["career"],
    "career": ["finance", "pmm"],
    "services": ["proof", "gtm", "pmm", "partner", "content", "aeo"],
    "proof": ["services", "gtm", "pmm", "aeo", "partner", "content"],
    "tools": ["gtm", "aeo", "seo", "partner"],
    "personal": ["career", "gtm"],
}
# Service page that best matches each cluster, offered in the related block when not already linked
SERVICE_FOR = {"seo": "aeo-seo-in-a-box", "aeo": "aeo-seo-in-a-box", "funnel": "gtm-in-a-box", "gtm": "gtm-in-a-box",
               "pmm": "pmm-in-a-box", "partner": "partner-revenue-in-a-box", "content": "content-in-a-box",
               "proof": "growth-in-a-box", "tools": "growth-in-a-box"}

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOCK_TAGS = {"a", "button", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "label", "code", "pre", "figure",
              "figcaption", "nav", "form", "select", "option", "svg", "noscript", "cite", "time", "table",
              "blockquote", "header", "footer", "aside", "small", "q"}
BLOCK_CLASS = ("cta", "td-track", "tr-sec", "hub-", "pf-", "card", "btn", "crumbs", "page-hero", "ph-", "il-",
               "kx-", "rel", "toc", "jump", "stat", "chip", "badge", "eyebrow", "pt-meta", "foot", "svc-", "win",
               "logo", "quote", "tile", "mm", "dd-", "nav", "audit", "form", "price", "plan-", "cal-", "calc")
TEXT_BLOCKS = {"p", "li", "dd"}
CAP = {"article": 12, "series": 10, "other": 6}

TOKEN_RE = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", re.S | re.I)


def slug_of(path):
    s = os.path.relpath(path, SITE)[:-5].replace(os.sep, "/")
    return "" if s == "index" else s


def scheduled_future():
    p = os.path.join(ROOT, "functions", "_middleware.js")
    if not os.path.exists(p):
        return set()
    js = open(p, encoding="utf-8").read()
    now = datetime.datetime.now(datetime.timezone.utc)
    if "--today" in sys.argv:
        now = datetime.datetime.fromisoformat(TODAY + "T12:00:00+00:00")
    out = set()
    for slug, ts in re.findall(r'"([a-z0-9-]+)":\s*"(\d{4}-\d\d-\d\dT[\d:]+Z)"', js):
        if datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) > now:
            out.add(slug)
    return out


def clean_title(h):
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    t = htmllib.unescape(m.group(1).strip()) if m else ""
    return t.split(" | ")[0].strip()


def norm_href(href):
    h = href.split("#")[0].split("?")[0]
    h = re.sub(r"^https?://(www\.)?syedcreates\.com", "", h)
    if h.startswith(("http", "mailto:", "tel:", "javascript:", "data:")) or h == "":
        return None
    h = h.lstrip("./").lstrip("/")
    h = re.sub(r"\.html$", "", h).rstrip("/")
    return "" if h in ("index",) else h


def main_bounds(h):
    m = re.search(r"<main\b[^>]*>", h)
    if not m:
        return None
    end = h.rfind("</main>")
    return (m.end(), end) if end > m.end() else None


def strip_previous(h):
    # unwrap contextual links
    h = re.sub(r'<a class="il" href="[^"]*">(.*?)</a>', r"\1", h, flags=re.S)
    # remove injected sections and schema
    h = re.sub(r'\n?<section class="[^"]*" data-il="(?:related|faq)">.*?</section><!--/il-->\n?', "", h, flags=re.S)
    h = re.sub(r'\n?<script type="application/ld\+json" id="il-faq">.*?</script>\n?', "", h, flags=re.S)
    h = re.sub(r'<span class="h1-kw">.*?</span> ?', "", h, flags=re.S)
    return h


def body_links(h):
    b = main_bounds(h)
    seg = h[b[0]:b[1]] if b else h
    out = set()
    for href in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', seg):
        n = norm_href(href)
        if n is not None:
            out.add(n)
    return out


def link_sets(h):
    """Return (prose, visible): links inside running copy, and all main links outside <nav> blocks."""
    b = main_bounds(h)
    if not b:
        return set(), set()
    parts = TOKEN_RE.split(h[b[0]:b[1]])
    stack, prose, visible = [], set(), set()
    for i, tok in enumerate(parts):
        if i % 2 == 0 or tok.startswith("<!--") or tok[:7].lower() in ("<script", "<style"):
            continue
        m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>", tok)
        if not m:
            continue
        closing, tag, rest = m.group(1), m.group(2).lower(), m.group(3)
        if closing:
            for j in range(len(stack) - 1, -1, -1):
                if stack[j][0] == tag:
                    del stack[j:]
                    break
            continue
        if tag == "a":
            hm = re.search(r'href="([^"]+)"', rest)
            n = norm_href(hm.group(1)) if hm else None
            if n is not None:
                if not any(t == "nav" for t, _ in stack):
                    visible.add(n)
                ok = (not any(t in BLOCK_TAGS for t, _ in stack)
                      and not any(any(k in c for k in BLOCK_CLASS) for _, c in stack)
                      and any(t in TEXT_BLOCKS for t, _ in stack))
                if ok:
                    prose.add(n)
        if tag not in VOID and not rest.rstrip().endswith("/"):
            cm = re.search(r'class="([^"]*)"', rest)
            stack.append((tag, cm.group(1) if cm else ""))
    return prose, visible


def page_kind(slug, h):
    if slug.startswith("thirtydays/"):
        return "series"
    if '"BlogPosting"' in h or '"@type":"Article"' in h or slug in FAQS:
        return "article"
    return "other"


def anchor_re(a):
    flags = 0 if (a.isupper() or re.fullmatch(r"[A-Z0-9\-]{2,6}", a)) else re.I
    return re.compile(r"(?<![\w/&-])(" + re.escape(htmllib.escape(a, quote=False)) + r")(?![\w-])", flags)


ANCHORS = {s: [anchor_re(a) for a in sorted(v[3], key=len, reverse=True)] for s, v in KW.items()}


def candidate_targets(slug, live, inbound):
    if slug not in KW:
        return []
    cl = KW[slug][2]
    allowed = [cl] + ADJ.get(cl, [])
    rank = {c: i for i, c in enumerate(allowed)}
    cands = [t for t in KW if t != slug and t in live and t not in NO_TARGET and KW[t][2] in rank and KW[t][3]]
    return sorted(cands, key=lambda t: (rank[KW[t][2]], inbound.get(t, 0), t))


def inject_contextual(h, slug, targets, already, cap):
    b = main_bounds(h)
    if not b or cap <= 0:
        return h, []
    seg = h[b[0]:b[1]]
    parts = TOKEN_RE.split(seg)
    stack = []  # (tag, classes, block_id)
    used_blocks = set()
    added = []
    block_counter = 0
    skip = set(already) | {slug}
    for i, tok in enumerate(parts):
        if not tok:
            continue
        if i % 2 == 1:  # tag
            if tok.startswith("<!--") or tok[:7].lower() in ("<script", "<style"):
                continue
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>", tok)
            if not m:
                continue
            closing, tag, rest = m.group(1), m.group(2).lower(), m.group(3)
            if closing:
                for j in range(len(stack) - 1, -1, -1):
                    if stack[j][0] == tag:
                        del stack[j:]
                        break
            elif tag not in VOID and not rest.rstrip().endswith("/"):
                cm = re.search(r'class="([^"]*)"', rest)
                bid = None
                if tag in TEXT_BLOCKS:
                    block_counter += 1
                    bid = block_counter
                dil = "data-il=" in rest
                stack.append((tag, (cm.group(1) if cm else "") + (" il-" if dil else ""), bid))
            continue
        # text token
        if len(added) >= cap or not tok.strip():
            continue
        if any(t in BLOCK_TAGS for t, _, _ in stack):
            continue
        if any(any(k in c for k in BLOCK_CLASS) for _, c, _ in stack):
            continue
        blk = next((bid for t, _, bid in reversed(stack) if t in TEXT_BLOCKS), None)
        if blk is None or blk in used_blocks:
            continue
        for t in targets:
            if t in skip:
                continue
            hit = None
            for rx in ANCHORS[t]:
                mm = rx.search(tok)
                if mm:
                    hit = mm
                    break
            if not hit:
                continue
            href = "/" + t
            tok = tok[:hit.start()] + f'<a class="il" href="{href}">' + hit.group(1) + "</a>" + tok[hit.end():]
            parts[i] = tok
            skip.add(t)
            used_blocks.add(blk)
            added.append(t)
            break
    return h[:b[0]] + "".join(parts) + h[b[1]:], added


def insertion_point(h):
    b = main_bounds(h)
    if not b:
        return None
    seg = h[b[0]:b[1]]
    marks = []
    for pat in (r'<section class="bx-sec svc-cta-sec"', r'id="s-related-insights"', r'id="s-other-case-studies"',
                r'Related <span[^>]*>Insights', r"Other Case Studies", r'<section class="tr-sec"'):
        m = re.search(pat, seg)
        if m:
            marks.append(m.start())
    if not marks:
        return b[1]
    idx = min(marks)
    s = seg.rfind("<section", 0, idx + 1)
    return b[0] + (s if s >= 0 else idx)


def faq_html(items):
    lis = "".join(f'<details class="sp-faq-item"><summary>{htmllib.escape(q, quote=False)}</summary>'
                  f"<p>{htmllib.escape(a, quote=False)}</p></details>" for q, a in items)
    return ('\n<section class="bx-sec il-faq" data-il="faq">\n  <div class="wrap bx-faqwrap">\n'
            '    <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
            '<h2 class="display" id="il-faq-h">Frequently Asked <span class="t3">Questions</span></h2></div>\n'
            f'    <div class="sp-faq-list">{lis}</div>\n  </div>\n</section><!--/il-->')


def faq_schema(slug, items):
    data = {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"https://syedcreates.com/{slug}#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in items]}
    return f'\n<script type="application/ld+json" id="il-faq">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>'


def existing_faq_pairs(h):
    i = h.find('id="faq"')
    if i < 0:
        return []
    seg = h[i:i + 20000]
    end = re.search(r"<h2\b", seg[10:])
    seg = seg[: end.start() + 10] if end else seg
    pairs = re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p>(.*?)</p>", seg, re.S)
    strip = lambda x: htmllib.unescape(re.sub(r"<[^>]+>", "", x)).strip()
    return [(strip(q), strip(a)) for q, a in pairs]


def related_html(slug, picks, titles):
    lis = "".join(f'<li><a href="/{t}"><span class="il-rel-k">{htmllib.escape(CLUSTERS[KW[t][2]])}</span>'
                  f'<span class="il-rel-t">{htmllib.escape(titles[t], quote=False)}</span></a></li>' for t in picks)
    return ('\n<section class="bx-sec il-rel" data-il="related">\n  <div class="wrap">\n'
            '    <h2 class="il-rel-h" id="il-keep-reading">Keep reading</h2>\n'
            f'    <ul class="il-rel-list">{lis}</ul>\n  </div>\n</section><!--/il-->')


def pick_related(slug, live, linked, inbound, n=6):
    if slug not in KW:
        return []
    cl = KW[slug][2]
    pool = [t for t in KW if t != slug and t in live and t not in NO_TARGET and t not in linked]
    same = sorted([t for t in pool if KW[t][2] == cl], key=lambda t: (inbound.get(t, 0), t))
    adj = []
    for c in ADJ.get(cl, []):
        adj += sorted([t for t in pool if KW[t][2] == c], key=lambda t: (inbound.get(t, 0), t))[:2]
    picks = same[:4]
    for t in adj:
        if len(picks) >= n - 1:
            break
        if t not in picks:
            picks.append(t)
    svc = SERVICE_FOR.get(cl)
    if svc and svc in live and svc not in linked and svc not in picks and svc != slug:
        picks.append(svc)
    for t in same[4:] + adj:
        if len(picks) >= n:
            break
        if t not in picks:
            picks.append(t)
    return picks[:n]


def add_h1_kw(h, slug):
    if slug not in KW or slug.startswith("thirtydays/") or KW[slug][2] == "personal" or slug in NO_INJECT:
        return h
    m = re.search(r"(<h1\b[^>]*>)(.*?)(</h1>)", h, re.S)
    if not m:
        return h
    h1_text = re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip().lower()
    primary = KW[slug][0].lower()
    label = clean_title(h)
    full = re.search(r"<title>(.*?)</title>", h, re.S)
    full = htmllib.unescape(full.group(1)).replace(" | Syed Hadi", "").strip() if full else label
    if primary not in label.lower() and primary in full.lower():
        label = full.replace(" | ", ": ")
    if not label or primary in h1_text or label.lower() in h1_text:
        return h
    words = [w for w in re.findall(r"[a-z0-9$%]+", primary) if len(w) > 2]
    if words and all(w in h1_text for w in words):
        return h
    return h[:m.end(1)] + f'<span class="h1-kw">{htmllib.escape(label, quote=False)}</span> ' + h[m.end(1):]


def update_schema(h, slug, changed):
    if slug not in KW:
        return h
    kws = ", ".join([KW[slug][0]] + KW[slug][1])

    def fix(m):
        raw = m.group(2)
        try:
            data = json.loads(raw)
        except Exception:
            return m.group(0)
        done = [False]

        def walk(d, want):
            if isinstance(d, dict):
                t = d.get("@type")
                ts = t if isinstance(t, list) else [t]
                if not done[0] and any(x in want for x in ts):
                    d["keywords"] = kws
                    if changed and "dateModified" in d:
                        d["dateModified"] = TODAY
                    done[0] = True
                for v in d.values():
                    walk(v, want)
            elif isinstance(d, list):
                for v in d:
                    walk(v, want)
        walk(data, {"BlogPosting", "Article", "TechArticle"})
        if not done[0]:
            walk(data, {"WebPage", "CollectionPage", "Service", "WebApplication", "AboutPage", "ProfessionalService"})
        if not done[0]:
            return m.group(0)
        return m.group(1) + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m.group(3)

    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', fix, h, flags=re.S)


def main():
    files = sorted(glob.glob(os.path.join(SITE, "*.html")) + glob.glob(os.path.join(SITE, "thirtydays", "*.html")))
    pages = {slug_of(f): (f, open(f, encoding="utf-8").read()) for f in files}
    future = scheduled_future()
    live = {s for s in pages if s not in future and not re.search(r'<meta name="robots" content="[^"]*noindex', pages[s][1])}
    titles = {s: clean_title(h) for s, (f, h) in pages.items()}

    base = {s: strip_previous(h) for s, (f, h) in pages.items()}
    inbound = {}
    for s, h in base.items():
        for t in body_links(h):
            if t != s:
                inbound[t] = inbound.get(t, 0) + 1

    changed, stats = [], []
    for s, (f, orig) in pages.items():
        h = base[s]
        if s in NO_INJECT or s.startswith("x-") or s not in KW:
            if h != orig:
                open(f, "w", encoding="utf-8").write(h)
            continue
        h = add_h1_kw(h, s)
        # FAQ
        items = FAQS.get(s)
        if s in FAQS and items is None:
            items_schema = existing_faq_pairs(h)
            if items_schema and '"FAQPage"' not in h:
                h = h.replace("</head>", faq_schema(s, items_schema) + "\n</head>", 1)
        elif items and '"FAQPage"' not in h:
            pt = insertion_point(h)
            if pt:
                h = h[:pt] + faq_html(items) + "\n" + h[pt:]
                h = h.replace("</head>", faq_schema(s, items) + "\n</head>", 1)
        # contextual links
        kind = page_kind(s, h)
        already = link_sets(h)[0]
        targets = candidate_targets(s, live, inbound)
        h, added = inject_contextual(h, s, targets, already, CAP[kind])
        for t in added:
            inbound[t] = inbound.get(t, 0) + 1
        # related block
        linked = link_sets(h)[1]
        picks = pick_related(s, live, linked, inbound)
        if picks:
            pt = insertion_point(h)
            if pt:
                h = h[:pt] + related_html(s, picks, titles) + "\n" + h[pt:]
                for t in picks:
                    inbound[t] = inbound.get(t, 0) + 1
        is_changed = h != orig
        h = update_schema(h, s, is_changed)
        if is_changed and re.search(r'<meta property="article:modified_time" content="[^"]*">', h):
            h = re.sub(r'(<meta property="article:modified_time" content=")[^"]*(">)', r"\g<1>" + TODAY + r"\2", h)
        if h != orig:
            open(f, "w", encoding="utf-8").write(h)
            changed.append(s)
        stats.append((s, len(added), len(picks)))

    # sitemap lastmod
    sm = os.path.join(SITE, "sitemap.xml")
    x = open(sm, encoding="utf-8").read()
    for s in changed:
        loc = "https://syedcreates.com/" + s
        x = re.sub(r"(<loc>" + re.escape(loc) + r"</loc><lastmod>)[^<]*(</lastmod>)", r"\g<1>" + TODAY + r"\2", x)
    open(sm, "w", encoding="utf-8").write(x)

    tot = sum(a for _, a, _ in stats)
    print(f"pages changed: {len(changed)}  contextual links: {tot}  related blocks: {sum(1 for _, _, r in stats if r)}")
    print(f"future (not linked yet): {sorted(future)}")
    if "-v" in sys.argv:
        for s, a, r in sorted(stats, key=lambda x: x[1]):
            print(f"  {a:2d} ctx  {r} rel  {s}")


if __name__ == "__main__":
    main()
