#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-07
Purpose: Builds site/ielts.html (free IELTS General Training course and mock test portal) from
         build/ielts_main.html, using site/pr-points-calculator.html as the shell for the shared
         head, nav and footer, so the page matches the rest of the site.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/ielts_page.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), "site")
URL = "https://syedcreates.com/ielts"
TITLE = "Free IELTS General Training Course and Mock Tests 2026"
DESC = ("Free IELTS General Training preparation: 16 lessons, a full timed mock test with instant band scores, "
        "Writing and Speaking practice, and 5, 10 or 30 day learning tracks. Optional Google sign-in to save progress.")
OG_IMG = "https://syedcreates.com/img/covers/og/ielts.jpg"
CSS_V = "20261208b"
JS_V = "20261208b"

FAQ = [
    ("Is this IELTS course really free?", "Yes. Every lesson, drill, mock test and learning track is free, with no paywall. You can use it without an account, or sign in with Google to save your progress across devices."),
    ("Is this for IELTS General Training or Academic?", "It is built for General Training, the version most people take for migration and work. The Listening and Speaking practice also suits Academic candidates, because those parts are identical in both tests."),
    ("How accurate is the band score?", "Listening and Reading bands use common raw-score conversions, so they are a reasonable estimate. Writing and Speaking bands come from your own self-assessment against the four official criteria, so treat them as a guide."),
    ("How does the Listening audio work?", "The recordings are played by your browser's built-in text-to-speech, with different voices for different speakers. In test mode each part plays once, like the real test; practice mode lets you replay."),
    ("Are these real IELTS questions?", "No. All passages, recordings and questions are original practice material written in the IELTS General Training format. This site is not affiliated with the British Council, IDP or Cambridge."),
    ("Which learning track should I choose?", "Choose the Fast track (5 days, about 3 hours a day) if your test is within a week, the Medium track (10 days, 1.5 to 2 hours a day) if it is two to three weeks away, or the Slow track (30 days, 45 to 60 minutes a day) if you have a month or more."),
    ("Do I need to sign in? What is stored?", "No, everything works without an account and progress stays in your browser. If you sign in with Google, your name, email, profile photo link and IELTS progress are stored so you can continue on any device. Writing answers and Speaking recordings are never uploaded, and you can delete your saved data at any time."),
    ("How long should I prepare for IELTS General?", "If your English is around band 6 already, four weeks of daily practice with the study plan is usually enough to get used to the format and gain half a band to a band. For a bigger jump, plan for two to three months."),
]

RELATED = [
    ("/pte-tef-preparation-guide", "Careers, jobs and migration", "PTE, IELTS General and TEF Canada Preparation Guide 2026"),
    ("/pr-points-calculator", "Careers, jobs and migration", "Australia PR Points and Canada CRS Calculator 2026"),
    ("/canada", "Careers, jobs and migration", "Canada Map for IT Careers: Jobs, Pros and Cons"),
    ("/software-careers-for-students", "Careers, jobs and migration", "Software Jobs for Students: Find Your Top 3 Roles"),
    ("/interview-prep", "Careers, jobs and migration", "Interview Prep: PMM, Partnerships and Sales Jobs, Bengaluru"),
    ("/jobs", "Careers, jobs and migration", "Growth, PMM and Product Manager Jobs"),
]


def jsonld():
    graph = [
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
         "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en",
         "datePublished": "2026-12-07", "dateModified": "2026-12-08", "breadcrumb": {"@id": URL + "#breadcrumb"},
         "author": {"@id": "https://syedcreates.com/#person"}},
        {"@type": "Course", "@id": URL + "#course", "name": "Free IELTS General Training Course and Mock Tests",
         "description": DESC, "url": URL, "inLanguage": "en", "isAccessibleForFree": True,
         "educationalLevel": "Intermediate to advanced English",
         "teaches": ["IELTS Listening", "IELTS General Training Reading", "IELTS General Training Writing (letter and essay)", "IELTS Speaking"],
         "provider": {"@type": "Person", "name": "Syed Hadi", "url": "https://syedcreates.com/"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "Free"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT28H"}},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Interview Prep", "item": "https://syedcreates.com/interview-prep"},
            {"@type": "ListItem", "position": 3, "name": "IELTS General", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def related():
    lis = "".join(f'<li><a href="{h}"><span class="il-rel-k">{k}</span><span class="il-rel-t">{t}</span></a></li>' for h, k, t in RELATED)
    return ('<section class="bx-sec il-rel" data-il="related">\n  <div class="wrap">\n    <h2 class="il-rel-h" id="il-keep-reading">Keep reading</h2>\n'
            f'    <ul class="il-rel-list">{lis}</ul>\n  </div>\n</section><!--/il-->\n')


def main():
    t = open(os.path.join(SITE, "pr-points-calculator.html"), encoding="utf-8").read()
    body = open(os.path.join(HERE, "ielts_main.html"), encoding="utf-8").read()
    hero_end = body.index("</header>") + len("</header>")
    hero, rest = body[:hero_end], body[hero_end:]

    head_end = t.index("</head>")
    head = t[:head_end]
    head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
    head = head.replace("https://syedcreates.com/pr-points-calculator", URL)
    head = re.sub(r'(property="og:title" content=")[^"]*', r"\g<1>" + TITLE, head)
    head = re.sub(r'(name="twitter:title" content=")[^"]*', r"\g<1>" + TITLE, head)
    head = re.sub(r'(property="og:description" content=")[^"]*', r"\g<1>" + DESC, head)
    head = re.sub(r'(name="twitter:description" content=")[^"]*', r"\g<1>" + DESC, head)
    head = re.sub(r'(property="og:image" content=")[^"]*', r"\g<1>" + OG_IMG, head)
    head = re.sub(r'(name="twitter:image" content=")[^"]*', r"\g<1>" + OG_IMG, head)
    head = re.sub(r'(property="og:image:alt" content=")[^"]*', r"\g<1>Free IELTS General Training course and mock tests", head)
    head = re.sub(r'<link rel="stylesheet" href="/assets/pr-calculator\.css[^"]*">', f'<link rel="stylesheet" href="/assets/ielts.css?v={CSS_V}">', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(), head, count=1, flags=re.S)
    assert "pr-points" not in head and "pr-calculator" not in head, "template leftovers in head"

    nav_start = t.index("<body")
    nav_end = t.index("</nav>") + len("</nav>")
    shell_top = t[nav_start:nav_end].replace('data-page="salarycalc"', 'data-page="tool_ielts"')
    foot_start = t.index('<footer class="site-foot">')
    foot_end = t.index("</footer>") + len("</footer>")
    footer = t[foot_start:foot_end]
    common = re.search(r'<script src="/assets/common\.js[^"]*"></script>', t).group(0)
    search = re.search(r'<script src="/assets/search\.js[^"]*" defer></script>', t).group(0)

    html = (head + "</head>\n" + shell_top + "\n" + hero + '\n<main id="main">' + rest + "\n" + related() + "</main>\n" + footer + "\n" + common + "\n" + search +
            f'\n<script src="/assets/ielts-data.js?v={JS_V}" defer></script>\n<script src="/assets/ielts.js?v={JS_V}" defer></script>\n<script src="/assets/ielts-cloud.js?v={JS_V}" defer></script>\n</body>\n</html>\n')
    open(os.path.join(SITE, "ielts.html"), "w", encoding="utf-8").write(html)
    print("wrote site/ielts.html", len(html), "bytes")


if __name__ == "__main__":
    main()
