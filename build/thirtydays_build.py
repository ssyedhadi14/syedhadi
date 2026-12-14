#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-11-30
# Purpose: Build the 30 Days of Search to Revenue series (Dec 2026): hub page site/thirtydays.html,
#          30 day pages site/thirtydays/<slug>.html, OG images, and a Substack-ready export.
# Owner: Syed Hadi
# Usage: python3 build/thirtydays_build.py   (source posts live in content/thirtydays/posts_*.md)
import glob, html, json, os, re, datetime
import markdown
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SRC = os.path.join(ROOT, "content", "thirtydays")
EXPORT = os.path.join(ROOT, "content", "thirtydays", "substack")
BASE = "https://syedcreates.com"
HUB = BASE + "/thirtydays"
SUBSTACK = "https://syedhadi.substack.com"
TODAY = "2026-11-30"
SERIES = "30 Days of Search to Revenue"
PHASES = {
    "seo": {"name": "SEO", "long": "SEO: get found", "days": range(1, 11), "color": "#5b3df5",
            "blurb": "Search intent, keyword research, clusters, technical fixes, on page, links and measurement."},
    "aeo": {"name": "AEO", "long": "AEO: get quoted by AI", "days": range(11, 21), "color": "#0f9d8a",
            "blurb": "How ChatGPT, Perplexity, Gemini and Google AI answers choose sources, and how to become one."},
    "rev": {"name": "Revenue", "long": "Funnel: leads to revenue", "days": range(21, 31), "color": "#e0582b",
            "blurb": "CTAs, lead magnets, landing pages, scoring, nurture, sales enablement, attribution and revenue math."},
}


def phase_of(d):
    return next(k for k, p in PHASES.items() if d in p["days"])


def esc(s):
    return html.escape(s, quote=True)


# ---------- load posts ----------
posts = []
for f in sorted(glob.glob(os.path.join(SRC, "posts_*.md"))):
    for blk in open(f, encoding="utf-8").read().split("=== ")[1:]:
        hdr, body = blk.split("\n---\n", 1)
        lines = hdr.strip().split("\n")
        d = int(lines[0])
        meta = dict(l.split(": ", 1) for l in lines[1:] if l)
        date = datetime.date(2026, 12, d)
        p = {"day": d, "slug": meta["slug"], "title": meta["title"], "desc": meta["desc"], "lede": meta.get("lede", ""), "body": body.strip(),
             "date": date.isoformat(), "date_h": f"Dec {d}", "date_long": date.strftime("%A, %d December 2026").replace(" 0", " "),
             "phase": phase_of(d)}
        p["url"] = f"{HUB}/{p['slug']}"
        p["path"] = f"/thirtydays/{p['slug']}"
        p["series_title"] = f"Dec {d} | Day {d} of 30: {p['title']}"
        posts.append(p)
posts.sort(key=lambda p: p["day"])
assert [p["day"] for p in posts] == list(range(1, 31))


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]


def md_to_html(body):
    h = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
    # ids on h2/h3
    h = re.sub(r"<h([23])>(.*?)</h\1>", lambda m: f'<h{m.group(1)} id="{slugify(re.sub("<[^>]+>", "", m.group(2)))}">{m.group(2)}</h{m.group(1)}>', h)
    # internal absolute links -> root relative
    h = h.replace('href="https://syedcreates.com/', 'href="/')
    # tables scroll on phones
    h = h.replace("<table>", '<div class="td-table"><table>').replace("</table>", "</table></div>")
    return h


def split_faq(body):
    if "\n## FAQ" not in body:
        return body, []
    main, faq = body.split("\n## FAQ", 1)
    qa = re.findall(r"### (.+?)\n(.+?)(?=\n### |\Z)", faq.strip(), re.S)
    return main, [(q.strip(), a.strip()) for q, a in qa]


SEO_TITLES = {1: 'SEO Starts With Search Intent, Not Keywords', 2: 'Keyword Research When Tools Show Zero Volume', 3: 'Topic Clusters and Pillar Pages for B2B SEO', 4: 'The One Afternoon Technical SEO Checklist', 5: 'On Page SEO: Anatomy of a Page That Ranks', 6: 'Internal Linking, the Free SEO Ranking Lever', 7: 'Content That Ranks in 2026: E-E-A-T and Briefs', 8: 'Programmatic SEO Without the Spam', 9: 'Backlinks and Digital PR for Small B2B Teams', 10: 'Measuring SEO Before Revenue Shows Up', 11: 'What Is AEO? Answer Engine Optimisation', 12: 'How AI Answer Engines Choose Sources to Cite', 13: 'Answer First Writing That Gets You Quoted', 14: 'Structured Data and Schema for AI Search', 15: 'Entity SEO: Make Your Brand Known to AI', 16: 'llms.txt, robots.txt and AI Crawlers Explained', 17: 'Get Cited by AI: Reviews, Lists, Communities', 18: 'Comparison Pages That AI Engines Quote', 19: 'How to Track AI Visibility and Share of Answer', 20: 'The 25 Point AEO Audit for Your Website', 21: 'Map SEO Content to the Funnel and Pipeline', 22: 'B2B Calls to Action That Match Search Intent', 23: 'B2B Lead Magnets That Actually Convert', 24: 'Anatomy of a B2B Landing Page That Converts', 25: 'Lead Scoring on Fit and Intent That Sales Trusts', 26: 'B2B Nurture Emails That Start Sales Calls', 27: 'Using SEO Content Inside the Sales Process', 28: 'Self Reported Attribution for SEO and AEO', 29: 'Organic CAC, Payback and the SEO Business Case', 30: 'SEO and AEO Recap Plus a 90 Day Plan'}


def short_title(p):
    return f"Dec {p['day']}: {SEO_TITLES[p['day']]}"
    t = f"Dec {p['day']}: {p['title']}"
    if len(t) <= 60:
        return t
    t2 = f"Dec {p['day']}: " + re.split(r"[:?]", p["title"])[0].strip()
    return t2 if len(t2) <= 60 else t2[:57].rsplit(" ", 1)[0] + "..."


# ---------- template ----------
tpl = open(os.path.join(SITE, "one-line-positioning-test.html"), encoding="utf-8").read()
HEAD_END = tpl.find("</head>")
head_tpl = tpl[:HEAD_END]
head_tpl = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head_tpl, flags=re.S)
body_open = tpl[HEAD_END:tpl.find('<header class="page-hero')]
foot = tpl[tpl.find('<footer class="site-foot">'):]
# root-relative paths so pages work inside /thirtydays/
def absolutise(s):
    return re.sub(r'((?:src|href)=")(?!/|https?:|#|mailto:|tel:|data:|javascript:)', r"\1/", s).replace('srcset="img/', 'srcset="/img/').replace(", img/", ", /img/")
body_open = absolutise(body_open)
foot = absolutise(foot)


def set_meta(h, title, desc, url, og, og_alt, otype="article", pub=None, mod=None):
    h = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", h, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    for prop in ("og:description",):
        h = re.sub(rf'(<meta property="{prop}" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = re.sub(r'(<meta name="twitter:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), h)
    h = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + esc(title), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<link rel="alternate" hreflang="[^"]*" href=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + og, h)
    h = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + esc(og_alt), h)
    h = re.sub(r'(<meta property="og:type" content=")[^"]*', lambda m: m.group(1) + otype, h)
    h = re.sub(r'(<meta property="article:section" content=")[^"]*', lambda m: m.group(1) + "Search and Revenue", h)
    if pub:
        h = re.sub(r'(<meta property="article:published_time" content=")[^"]*', lambda m: m.group(1) + pub, h)
        h = re.sub(r'(<meta property="article:modified_time" content=")[^"]*', lambda m: m.group(1) + (mod or pub), h)
    else:
        h = re.sub(r'<meta property="article:[^>]*>\n?', "", h)
    h = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', "", h)
    return h


PERSON = {"@type": "Person", "@id": BASE + "/#person", "name": "Syed Hadi", "url": BASE + "/about"}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>\n"


CSS = '<link rel="stylesheet" href="/assets/thirtydays.css?v=20261130a">\n'

# ---------- OG images ----------
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FR = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
OGDIR = os.path.join(SITE, "img", "covers", "og", "thirtydays")
os.makedirs(OGDIR, exist_ok=True)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def og_image(name, kicker, title, color, day=None):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (13, 11, 26))
    dr = ImageDraw.Draw(im)
    c = hexrgb(color)
    # glow
    glow = Image.new("RGB", (W, H), (13, 11, 26))
    gd = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        a = (520 - r) / 520
        col = tuple(int(13 + (cc - 13) * a * 0.55) for cc in c)
        gd.ellipse((W - 260 - r, -120 - r, W - 260 + r, -120 + r), fill=col)
    im = Image.blend(im, glow, 0.9); dr = ImageDraw.Draw(im)
    # progress dots
    for i in range(30):
        x = 80 + i * 34; y = 560
        pk = phase_of(i + 1); pc = hexrgb(PHASES[pk]["color"])
        on = day is None or i + 1 <= day
        dr.rounded_rectangle((x, y, x + 24, y + 10), 5, fill=pc if on else (52, 46, 80))
    fk = ImageFont.truetype(FR, 30); fb = ImageFont.truetype(FB, 64 if len(title) < 70 else 54)
    dr.text((80, 70), kicker.upper(), font=fk, fill=(201, 191, 255))
    y = 140
    for ln in wrap(dr, title, fb, 980)[:4]:
        dr.text((80, y), ln, font=fb, fill=(255, 255, 255)); y += int(fb.size * 1.18)
    if day:
        fd = ImageFont.truetype(FB, 150)
        dr.text((W - 80, 470), f"{day:02d}", font=fd, fill=c, anchor="rs")
    dr.text((80, 505), "syedcreates.com/thirtydays", font=ImageFont.truetype(FR, 26), fill=(167, 159, 208))
    im.save(os.path.join(OGDIR, name), "JPEG", quality=86, optimize=True, progressive=True)


og_image("hub.jpg", "December 2026 · 30 posts · SEO, AEO, revenue", "30 Days of Search to Revenue", "#5b3df5")
for p in posts:
    og_image(f"day-{p['day']:02d}.jpg", f"Dec {p['day']} · Day {p['day']} of 30 · {PHASES[p['phase']]['name']}", p["title"], PHASES[p["phase"]]["color"], p["day"])


# ---------- shared bits ----------
def tracker(cur=None):
    out = ['<nav class="td-track" aria-label="All 30 days"><ol>']
    for p in posts:
        cls = f"td-dot ph-{p['phase']}" + (" is-cur" if cur == p["day"] else "")
        aria = ' aria-current="page"' if cur == p["day"] else ""
        out.append(f'<li><a class="{cls}" href="{p["path"]}" data-day="{p["day"]}" title="Dec {p["day"]}: {esc(p["title"])}"{aria}><span>{p["day"]}</span></a></li>')
    out.append("</ol></nav>")
    return "".join(out)


def card(p, small=False):
    ph = PHASES[p["phase"]]
    return (f'<a class="td-card ph-{p["phase"]}" href="{p["path"]}" data-day="{p["day"]}">'
            f'<span class="td-card-top"><span class="td-date">Dec {p["day"]}</span><span class="td-status" data-status></span></span>'
            f'<b>{esc(p["title"])}</b>'
            + ("" if small else f'<small>{esc(p["desc"].split(". ", 1)[1] if ". " in p["desc"] else p["desc"])}</small>')
            + f'<em>Day {p["day"]} · {ph["name"]}</em><i class="td-check" aria-hidden="true"></i></a>')


SERIES_JS = '<script src="/assets/thirtydays.js?v=20261130a" defer></script>\n'

# ---------- day pages ----------
os.makedirs(os.path.join(SITE, "thirtydays"), exist_ok=True)
for i, p in enumerate(posts):
    ph = PHASES[p["phase"]]
    main_md, faq = split_faq(p["body"])
    art = md_to_html(main_md)
    faq_html = ""
    if faq:
        faq_html = '<h2 id="faq">FAQ</h2>' + "".join(
            f'<h3 id="{slugify(q)}">{esc(q)}</h3>' + markdown.markdown(a).replace('href="https://syedcreates.com/', 'href="/') for q, a in faq)
    prev_p = posts[i - 1] if i else None
    next_p = posts[i + 1] if i < 29 else None
    title_tag = short_title(p)
    og = f"{BASE}/img/covers/og/thirtydays/day-{p['day']:02d}.jpg"
    head = set_meta(head_tpl, title_tag, p["desc"], p["url"], og, f"Day {p['day']} of 30: {p['title']}", "article", TODAY, TODAY)
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": p["url"] + "#webpage", "url": p["url"], "name": title_tag, "description": p["desc"],
         "isPartOf": {"@id": BASE + "/#website"}, "inLanguage": "en-IN", "datePublished": TODAY, "dateModified": TODAY,
         "breadcrumb": {"@id": p["url"] + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": p["url"] + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": SERIES, "item": HUB},
            {"@type": "ListItem", "position": 3, "name": f"Day {p['day']}", "item": p["url"]}]},
        {"@type": "BlogPosting", "@id": p["url"] + "#post", "headline": p["series_title"][:110], "name": p["title"],
         "description": p["desc"], "image": og, "datePublished": TODAY, "dateModified": TODAY,
         "author": PERSON, "publisher": PERSON, "mainEntityOfPage": {"@id": p["url"] + "#webpage"},
         "articleSection": ph["long"], "position": p["day"],
         "isPartOf": {"@type": "CreativeWorkSeries", "@id": HUB + "#series", "name": SERIES, "url": HUB},
         "keywords": f"{ph['name']}, SEO, AEO, B2B marketing, 30 day series", "inLanguage": "en-IN"},
    ]}
    if faq:
        graph["@graph"].append({"@type": "FAQPage", "@id": p["url"] + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a)}} for q, a in faq]})
    head += CSS + ld(graph)
    nav_pn = '<nav class="td-pn" aria-label="Previous and next day">'
    nav_pn += (f'<a class="td-pn-a" href="{prev_p["path"]}"><small>&larr; Dec {prev_p["day"]}</small><b>{esc(prev_p["title"])}</b></a>' if prev_p else
               f'<a class="td-pn-a" href="/thirtydays"><small>&larr; Series home</small><b>{SERIES}</b></a>')
    nav_pn += (f'<a class="td-pn-a td-pn-next" href="{next_p["path"]}"><small>Dec {next_p["day"]} &rarr;</small><b>{esc(next_p["title"])}</b></a>' if next_p else
               f'<a class="td-pn-a td-pn-next" href="/thirtydays"><small>All 30 days &rarr;</small><b>{SERIES}</b></a>')
    nav_pn += "</nav>"
    same = [q for q in posts if q["phase"] == p["phase"] and q["day"] != p["day"]]
    rel = sorted(same, key=lambda q: abs(q["day"] - p["day"]))[:3]
    body = body_open + f'''<header class="page-hero td-hero ph-{p['phase']}">
  <div class="wrap"><div class="ph-copy">
    <div class="crumbs"><a href="/">Home</a> / <a href="/thirtydays">30 Days</a> / Day {p['day']}</div>
    <div class="td-kicker"><span class="td-chip">Dec {p['day']}</span><span>Day {p['day']} of 30</span><span class="td-ph">{ph['long']}</span></div>
    <h1 class="display">{esc(p['title'])}</h1>
    <p>{esc(p['lede'] or (p['desc'].split('. ', 1)[1] if '. ' in p['desc'] else p['desc']))}</p>
  </div>
  <div class="td-bignum" aria-hidden="true">{p['day']:02d}</div>
  </div>
</header>
<main id="main">
<section class="bx-sec td-trackwrap"><div class="wrap">{tracker(p['day'])}</div></section>
<section class="bx-sec" style="padding-top:8px">
  <div class="wrap pt-wrap">
    <div class="pt-meta"><img decoding="async" src="/img/syed-hadi-2026.webp" alt="Syed Hadi" width="40" height="40" loading="lazy"><span><b>Syed Hadi</b><small>{p['date_long']} &middot; {SERIES} &middot; Day {p['day']}</small></span></div>
    <article class="pt-body td-body">{art}{faq_html}</article>
    <label class="td-done"><input type="checkbox" data-done="{p['day']}"> <span>I finished today's task</span></label>
    {nav_pn}
    <div class="pt-cta reveal"><b>Get each day in your inbox</b><p>One post a day through December on Substack, free. Or, if you want this built for your company, let us talk.</p><div class="bx-ctas" style="justify-content:flex-start"><a class="btn btn-primary" data-track="substack_click" href="{SUBSTACK}/subscribe" target="_blank" rel="noopener">Subscribe on Substack</a><a class="btn btn-ghost" data-track="schedule_click" href="/schedule-meeting">Schedule meeting</a><a class="btn btn-ghost" href="/aeo-seo-in-a-box">AEO and SEO in a box</a></div></div>
  </div>
</section>
<section class="bx-sec kx-sec" aria-labelledby="kx-t"><div class="wrap"><span class="eyebrow">More from {ph['long']}</span><h2 id="kx-t" class="kx-h">Keep going in the series</h2><div class="kx-grid">{''.join(card(q, True) for q in rel)}</div></div></section>
</main>
''' + foot.replace("</body>", SERIES_JS + "</body>")
    open(os.path.join(SITE, "thirtydays", p["slug"] + ".html"), "w", encoding="utf-8").write(head + body)

# ---------- hub ----------
HUB_TITLE = "30 Days of Search to Revenue: SEO, AEO and Funnel"
HUB_DESC = "A free 30 day series for December 2026: 10 days of SEO, 10 days of AEO for AI search, and 10 days turning traffic into leads, pipeline and revenue."
hub_faq = [
    ("What is the 30 Days of Search to Revenue series?",
     "It is a free series of 30 practical posts published one a day through December 2026. Days 1 to 10 cover SEO, days 11 to 20 cover answer engine optimisation for AI search, and days 21 to 30 cover turning visibility into leads, pipeline and revenue. Every post ends with a task you can finish in under an hour."),
    ("Who is this series for?",
     "Founders, marketers and growth leads at B2B companies, especially startups and SaaS or security vendors, who want search and AI visibility that produces pipeline rather than vanity traffic."),
    ("Do I need to read the days in order?",
     "It helps, because each block builds on the one before: AEO depends on the SEO foundation, and the funnel block assumes you are getting found. Each post also stands alone, so you can jump to the day you need."),
    ("How do I get each day by email?",
     "Subscribe free on Substack at syedhadi.substack.com. Each post lands in your inbox on its December date, and all 30 posts are collected on this page."),
]
og = f"{BASE}/img/covers/og/thirtydays/hub.jpg"
head = set_meta(head_tpl, HUB_TITLE, HUB_DESC, HUB, og, "30 Days of Search to Revenue, December 2026", "website")
graph = {"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "@id": HUB + "#webpage", "url": HUB, "name": HUB_TITLE, "description": HUB_DESC,
     "isPartOf": {"@id": BASE + "/#website"}, "inLanguage": "en-IN", "datePublished": TODAY, "dateModified": TODAY,
     "author": PERSON, "mainEntity": {"@id": HUB + "#series"}},
    {"@type": "CreativeWorkSeries", "@id": HUB + "#series", "name": SERIES, "url": HUB, "author": PERSON,
     "startDate": "2026-12-01", "endDate": "2026-12-30", "description": HUB_DESC, "inLanguage": "en-IN",
     "hasPart": [{"@type": "BlogPosting", "@id": p["url"] + "#post", "url": p["url"], "headline": p["title"], "position": p["day"],
                  "description": p["desc"], "image": f"{BASE}/img/covers/og/thirtydays/day-{p['day']:02d}.jpg",
                  "datePublished": TODAY, "dateModified": TODAY, "author": {"@id": BASE + "/#person"}} for p in posts]},
    {"@type": "ItemList", "@id": HUB + "#list", "name": SERIES, "numberOfItems": 30, "itemListElement": [
        {"@type": "ListItem", "position": p["day"], "url": p["url"], "name": f"Dec {p['day']}: {p['title']}"} for p in posts]},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": SERIES, "item": HUB}]},
    {"@type": "FAQPage", "@id": HUB + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in hub_faq]},
]}
head += CSS + ld(graph)
sections = ""
for k, ph in PHASES.items():
    ps = [p for p in posts if p["phase"] == k]
    a, b = ps[0]["day"], ps[-1]["day"]
    sections += f'''<section class="bx-sec td-phase ph-{k}" id="{k}" aria-labelledby="h-{k}"><div class="wrap">
  <div class="td-phase-head reveal"><span class="td-ph-n">Dec {a} to {b}</span><h2 id="h-{k}" class="display">{ph['long']}</h2><p>{ph['blurb']}</p><span class="td-ph-prog" data-phase-prog="{a}-{b}"></span></div>
  <div class="td-grid">{''.join(card(p) for p in ps)}</div>
</div></section>
'''
faq_html = "".join(f'<details class="td-faq"><summary><h3>{esc(q)}</h3></summary><p>{esc(a)}</p></details>' for q, a in hub_faq)
body = body_open + f'''<header class="page-hero td-hero td-hub-hero">
  <div class="wrap"><div class="ph-copy">
    <div class="crumbs"><a href="/">Home</a> / 30 Days</div>
    <div class="td-kicker"><span class="td-chip">December 2026</span><span>One post a day</span><span class="td-ph">Free on Substack</span></div>
    <h1 class="display">30 days from <span class="tg1">search to revenue.</span></h1>
    <p>Ten days to get found on Google. Ten days to get quoted by AI. Ten days to turn that attention into leads, pipeline and revenue. Every post ends with one task you can finish in under an hour. The series is free on Substack, with one post a day from December 1 to 30, 2026.</p>
    <div class="bx-ctas" style="justify-content:flex-start"><a class="btn btn-primary" data-track="substack_click" href="{SUBSTACK}/subscribe" target="_blank" rel="noopener">Get it in your inbox</a><a class="btn btn-ghost td-ghost" href="{posts[0]['path']}">Start with Day 1</a></div>
  </div>
  <div class="td-hero-stats" aria-label="Series at a glance"><div><b>30</b><small>posts, Dec 1 to 30</small></div><div><b>3</b><small>blocks: SEO, AEO, revenue</small></div><div><b>30</b><small>one hour tasks</small></div></div>
  </div>
</header>
<main id="main">
<section class="bx-sec td-today-sec"><div class="wrap">
  <div class="td-today reveal" data-today>
    <div><span class="eyebrow">Where we are</span><h2 class="td-today-h" data-today-h>The series starts on 1 December</h2><p data-today-p>Subscribe now and Day 1 lands in your inbox on the first morning of December.</p></div>
    <div class="td-today-r"><a class="btn btn-primary" data-today-a href="{posts[0]['path']}">Read Day 1</a><div class="td-mine"><b data-mine>0</b><small>of 30 tasks you have ticked off on this device</small></div></div>
  </div>
  {tracker()}
  <ul class="td-legend"><li class="ph-seo">Dec 1 to 10: SEO</li><li class="ph-aeo">Dec 11 to 20: AEO</li><li class="ph-rev">Dec 21 to 30: Revenue</li></ul>
</div></section>
{sections}
<section class="bx-sec td-why"><div class="wrap td-why-in">
  <div class="reveal"><span class="eyebrow">Why this order</span><h2 class="display">Why does the series go SEO, then AEO, then <span class="t1">revenue?</span></h2></div>
  <div class="reveal td-why-copy"><p>Answer engines like ChatGPT, Perplexity and Google's AI answers mostly retrieve pages that are already crawlable, indexed and relevant. So SEO comes first: it is the ground AI visibility stands on. AEO then makes your pages easy to quote and your brand easy to trust. And none of it matters unless visibility turns into pipeline, which is why the last ten days are about conversion and revenue.</p>
  <p>If you would rather have this built than build it yourself, that is what <a href="/aeo-seo-in-a-box">AEO and SEO Ranking in a Box</a> does, or <a href="/schedule-meeting">schedule a meeting</a> and we will look at your setup.</p></div>
</div></section>
<section class="bx-sec"><div class="wrap td-faq-wrap"><div class="sec-head reveal"><span class="eyebrow">FAQ</span><h2 class="display">Questions about the <span class="t2">series</span></h2></div>{faq_html}</div></section>
</main>
''' + foot.replace("</body>", SERIES_JS + "</body>")
open(os.path.join(SITE, "thirtydays.html"), "w", encoding="utf-8").write(head + body)

# ---------- Substack export ----------
os.makedirs(EXPORT, exist_ok=True)
for p in posts:
    main_md, faq = split_faq(p["body"])
    top = (f"*Day {p['day']} of 30 in {SERIES}. {PHASES[p['phase']]['long']}. "
           f"All 30 days: [syedcreates.com/thirtydays]({HUB})*\n\n")
    bottom = ("\n\n## FAQ\n\n" + "\n\n".join(f"**{q}**\n\n{a}" for q, a in faq) if faq else "")
    nxt = posts[p["day"]] if p["day"] < 30 else None
    tail = ("\n\n---\n\n" + (f"**Tomorrow, Dec {nxt['day']}:** {nxt['title']}\n\n" if nxt else "")
            + f"Read this post with its checklist on the web: [{p['url'].replace('https://', '')}]({p['url']})\n\n"
            + f"If this was useful, forward it to one person on your team. And if you want this built for your company, [book a call](https://syedcreates.com/schedule-meeting).")
    md_full = top + main_md.strip() + bottom + tail
    fn = f"{p['day']:02d}-{p['slug']}"
    open(os.path.join(EXPORT, fn + ".md"), "w", encoding="utf-8").write(
        f"Title: {p['series_title']}\nSubtitle: {p['desc'].split('. ', 1)[1] if '. ' in p['desc'] else p['desc']}\nSchedule: {p['date']} 08:00 IST\nWeb version: {p['url']}\n\n---\n\n" + md_full)
    h = markdown.markdown(md_full, extensions=["tables", "fenced_code", "sane_lists"])
    open(os.path.join(EXPORT, fn + ".html"), "w", encoding="utf-8").write(
        f"<!doctype html><meta charset='utf-8'><title>{esc(p['series_title'])}</title><h1>{esc(p['series_title'])}</h1><h3>{esc(p['desc'])}</h3>{h}")
with open(os.path.join(EXPORT, "schedule.csv"), "w", encoding="utf-8") as f:
    f.write("day,publish_date_ist,title,subtitle,web_url,file\n")
    for p in posts:
        sub = p['desc'].split('. ', 1)[1] if '. ' in p['desc'] else p['desc']
        f.write(f'{p["day"]},{p["date"]} 08:00,"{p["series_title"].replace(chr(34), "")}","{sub.replace(chr(34), "")}",{p["url"]},{p["day"]:02d}-{p["slug"]}.md\n')
print("built", len(posts), "day pages + hub + export")
