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
TITLE = "IELTS General Training Course, Mocks and AI Marking 2026"
DESC = ("IELTS General Training course for ₹99: 16 lessons, timed mock tests, AI marking for Writing and "
        "Speaking, band 9 tips and 5, 10 or 30 day plans.")
MODIFIED = "2026-12-08"
OG_IMG = "https://syedcreates.com/img/covers/og/ielts.jpg"
CSS_V = "20261208g"
JS_V = "20261208g"

FAQ = [
    ("How much does this IELTS course cost?", "The key facts, exam overview and FAQ are free to read. The full course, with all 16 lessons, drills, timed mock tests, AI marking for Writing and Speaking, video lists and learning tracks, is a one time ₹99 unlock (down from ₹399). It is tied to your Google sign-in, so your access, scores and feedback follow you to any device."),
    ("What is the difference between IELTS General Training and IELTS Academic?", "Listening and Speaking are the same in both tests. Reading and Writing differ: General Training Reading uses everyday and workplace texts, and Writing Task 1 is a letter instead of a graph description. Because the texts are easier, General Training Reading needs more correct answers for the same band."),
    ("How long is the IELTS General Training test?", "2 hours and 45 minutes in total: Listening 30 minutes, Reading 60 minutes, Writing 60 minutes and Speaking 11 to 14 minutes. Listening, Reading and Writing are taken together with no break. Speaking can be on the same day or within 7 days, depending on the test centre."),
    ("How is the IELTS overall band score calculated?", "Your overall band is the average of your four skill bands, rounded to the nearest half band. An average ending in .25 rounds up to the next half band and one ending in .75 rounds up to the next whole band, so 6.25 becomes 6.5, 6.75 becomes 7.0 and 6.125 becomes 6.0."),
    ("How many correct answers do I need for band 7 in IELTS General Training?", "On average, about 30 out of 40 in Listening and about 35 out of 40 in General Training Reading give band 7. These are the official averages; the exact mark varies slightly between test versions. Writing and Speaking are marked by examiners against four criteria each."),
    ("How can I get band 9 in IELTS General Training?", "Band 9 needs 39 or 40 correct in Listening, 40 in General Training Reading, and near-perfect accuracy in Writing and Speaking. The Resources section on this page has free videos, band 9 tips, smart tricks and a short action plan for each skill, linked to timed mock tests so you can practise under real conditions."),
    ("Is this for IELTS General Training or Academic?", "It is built for General Training, the version most people take for migration and work. The Listening and Speaking practice also suits Academic candidates, because those parts are identical in both tests."),
    ("How accurate is the band score on this site?", "Listening and Reading bands use the published raw-score conversions, so they are a reasonable estimate. Writing and Speaking are marked by AI against the four public IELTS criteria, which is a strong guide but can differ from a real examiner by about half a band. Only an official IELTS test gives a certified result."),
    ("How does the AI marking work?", "When you finish the Writing test, an AI examiner scores your letter and essay on Task Achievement or Response, Coherence and Cohesion, Lexical Resource and Grammatical Range and Accuracy, then lists what worked, what to fix and corrections from your own text. In the Speaking test each part is recorded, turned into text and scored on fluency, vocabulary, grammar and an estimate of pronunciation, with band 8 sample answers. Listening and Reading results get AI insight into the patterns behind your mistakes, and the AI coach reads your whole history to plan your next week."),
    ("How does the Listening audio work?", "The recordings are played by your browser's built-in text-to-speech, with different voices for different speakers. In test mode each part plays once, like the real test; practice mode lets you replay."),
    ("Are these real IELTS questions?", "No. All passages, recordings and questions are original practice material written in the IELTS General Training format. This site is not affiliated with the British Council, IDP or Cambridge."),
    ("Which learning track should I choose?", "Choose the Fast track (5 days, about 3 hours a day) if your test is within a week, the Medium track (10 days, 1.5 to 2 hours a day) if it is two to three weeks away, or the Slow track (30 days, 45 to 60 minutes a day) if you have a month or more."),
    ("Do I need to sign in? What is stored?", "Yes, for tests, drills and tracking; reading the lessons and resources needs no account. Your name, email, profile photo link, IELTS progress and AI feedback reports (including your writing and the text transcript of your speaking) are saved to your account so you can review them on any device. Speaking audio is only turned into text and is not stored. You can delete all of it from the dashboard at any time."),
    ("How long should I prepare for IELTS General Training?", "If your English is around band 6 already, four weeks of daily practice is usually enough to get used to the format and gain half a band to a band. For a bigger jump, plan for two to three months."),
]

LISTEN_TABLE = [("39 to 40", "9"), ("37 to 38", "8.5"), ("35 to 36", "8"), ("32 to 34", "7.5"), ("30 to 31", "7"), ("26 to 29", "6.5"),
                ("23 to 25", "6"), ("18 to 22", "5.5"), ("16 to 17", "5"), ("13 to 15", "4.5"), ("10 to 12", "4")]
READ_TABLE = [("40", "9"), ("39", "8.5"), ("37 to 38", "8"), ("36", "7.5"), ("35", "7"), ("32 to 34", "6.5"),
              ("30 to 31", "6"), ("27 to 29", "5.5"), ("23 to 26", "5"), ("19 to 22", "4.5"), ("15 to 18", "4")]
FORMAT = [("Listening", "30 min (+10 min to transfer answers on paper)", "40 questions, 4 recordings"),
          ("Reading", "60 min", "40 questions, 3 sections of everyday and workplace texts"),
          ("Writing", "60 min", "Task 1 letter (150+ words), Task 2 essay (250+ words)"),
          ("Speaking", "11 to 14 min", "3 parts, face to face with an examiner")]
SYLLABUS = [
    ("Getting started", "Test format, scoring and target bands", "PT20M"),
    ("Listening", "Forms and spelling, distractors, multiple choice and lecture note completion", "PT45M"),
    ("Reading", "Scanning, TRUE FALSE NOT GIVEN, headings, summaries and timing", "PT45M"),
    ("Writing", "Task 1 letters, tone, Task 2 essay structure and marking criteria", "PT1H"),
    ("Speaking", "Part 1 answers, the Part 2 long turn and Part 3 discussion", "PT45M"),
    ("Test day", "Checklist for the day of the test", "PT10M"),
]
MOCKS = [("IELTS General Training Listening mock test", "PT30M", "40 auto-scored questions across 4 parts with an estimated band"),
         ("IELTS General Training Reading mock test", "PT60M", "40 auto-scored questions across 3 sections with an estimated band"),
         ("IELTS General Training Writing mock test", "PT60M", "A letter and an essay, AI marked on the four official criteria with corrections and model answers"),
         ("IELTS Speaking mock test", "PT14M", "All 3 parts, recorded, transcribed and AI marked with band 8 sample answers")]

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
         "datePublished": "2026-12-07", "dateModified": MODIFIED, "breadcrumb": {"@id": URL + "#breadcrumb"},
         "author": {"@id": "https://syedcreates.com/#person"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG},
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#key-facts .ix-answer"]}},
        {"@type": "Course", "@id": URL + "#course", "name": "IELTS General Training Course and Mock Tests",
         "description": DESC, "url": URL, "inLanguage": "en", "isAccessibleForFree": True,
         "educationalLevel": "Intermediate to advanced English",
         "teaches": ["IELTS Listening", "IELTS General Training Reading", "IELTS General Training Writing (letter and essay)", "IELTS Speaking"],
         "provider": {"@type": "Organization", "name": "syedcreates.com", "url": "https://syedcreates.com/", "founder": {"@id": "https://syedcreates.com/#person"}},
         "author": {"@id": "https://syedcreates.com/#person"},
         "image": OG_IMG, "dateModified": MODIFIED,
         "about": [{"@type": "Thing", "name": "IELTS General Training"}, {"@type": "Thing", "name": "English language test preparation"}],
         "keywords": "IELTS General Training, IELTS mock test, IELTS band score, IELTS band 9 tips, free IELTS course",
         "coursePrerequisites": "Intermediate English (around CEFR B1 or IELTS band 5 and above)",
         "educationalCredentialAwarded": "None (free self-study course)",
         "syllabusSections": [{"@type": "Syllabus", "name": n, "description": d, "timeRequired": t} for n, d, t in SYLLABUS],
         "hasPart": [{"@type": "LearningResource", "name": n, "learningResourceType": "Practice test", "educationalUse": "assessment",
                      "timeRequired": t, "description": d, "isAccessibleForFree": True, "url": URL + "#mock"} for n, t, d in MOCKS],
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "Free"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT28H", "inLanguage": "en", "location": {"@type": "VirtualLocation", "url": URL}}},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Interview Prep", "item": "https://syedcreates.com/interview-prep"},
            {"@type": "ListItem", "position": 3, "name": "IELTS General", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def esc(x):
    return x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def faq_html():
    return "\n".join(f"      <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ)


def key_facts():
    rows = lambda t: "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in t)
    fmt = "".join(f"<tr><th scope=\"row\">{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in FORMAT)
    return f'''<section class="bx-sec ix-sec" id="key-facts">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Key facts</p><h2>IELTS General Training at a glance</h2><p>The short answers people search for most, with the official numbers.</p></div>
    <div class="ix-facts">
      <div class="ix-fact"><h3>What is IELTS General Training?</h3><p class="ix-answer">IELTS General Training is the English test most people take to work or migrate to an English-speaking country, including Canada, Australia, New Zealand and the UK. It tests Listening, Reading, Writing and Speaking, and gives a band from 0 to 9 for each skill and overall.</p></div>
      <div class="ix-fact"><h3>How is the overall band calculated?</h3><p class="ix-answer">It is the average of your four skill bands, rounded to the nearest half band. An average of 6.25 becomes 6.5, 6.75 becomes 7.0, and 6.125 becomes 6.0.</p>
        <p class="ix-fact-sub">In Writing, Task 2 (the essay) counts twice as much as Task 1 (the letter).</p></div>
      <div class="ix-fact ix-fact-wide"><h3>How long is the test?</h3><p class="ix-answer">2 hours and 45 minutes. Listening, Reading and Writing are taken together with no break; Speaking can be on the same day or within 7 days.</p>
        <div class="ix-tablewrap"><table class="ix-table"><caption class="sr-only">IELTS General Training test format</caption><thead><tr><th scope="col">Part</th><th scope="col">Time</th><th scope="col">What you do</th></tr></thead><tbody>{fmt}</tbody></table></div></div>
      <div class="ix-fact ix-fact-wide"><h3>How many correct answers for each band?</h3><p class="ix-answer">About 30 out of 40 in Listening and about 35 out of 40 in General Training Reading give band 7. Band 9 needs 39 or 40 in Listening and 40 in General Training Reading.</p>
        <div class="ix-band-tables">
          <div class="ix-tablewrap"><table class="ix-table"><caption>Listening (Academic and General)</caption><thead><tr><th scope="col">Correct out of 40</th><th scope="col">Band</th></tr></thead><tbody>{rows(LISTEN_TABLE)}</tbody></table></div>
          <div class="ix-tablewrap"><table class="ix-table"><caption>General Training Reading</caption><thead><tr><th scope="col">Correct out of 40</th><th scope="col">Band</th></tr></thead><tbody>{rows(READ_TABLE)}</tbody></table></div>
        </div>
        <p class="ix-note">Bands 5, 6, 7 and 8 in Listening (16, 23, 30, 35) and bands 4 to 7 in General Training Reading (15, 23, 30, 35) are the official averages published by IELTS. The other rows are the usual conversions; the exact mark varies a little between test versions. Our mock tests use these tables.</p></div>
    </div>
  </div>
</section>
'''


def related():
    lis = "".join(f'<li><a href="{h}"><span class="il-rel-k">{k}</span><span class="il-rel-t">{t}</span></a></li>' for h, k, t in RELATED)
    return ('<section class="bx-sec il-rel" data-il="related">\n  <div class="wrap">\n    <h2 class="il-rel-h" id="il-keep-reading">Keep reading</h2>\n'
            f'    <ul class="il-rel-list">{lis}</ul>\n  </div>\n</section><!--/il-->\n')


def main():
    t = open(os.path.join(SITE, "pr-points-calculator.html"), encoding="utf-8").read()
    body = open(os.path.join(HERE, "ielts_main.html"), encoding="utf-8").read()
    body = re.sub(r'(<div class="ix-faq">\n).*?(\n    </div>\n    <p class="ix-note">Planning)', lambda m: m.group(1) + faq_html() + m.group(2), body, count=1, flags=re.S)
    assert body.count("<details><summary>") == len(FAQ), "FAQ injection failed"
    kf = '<section class="bx-sec ix-sec" id="course">'
    assert kf in body
    body = body.replace(kf, key_facts() + "\n" + kf, 1)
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
    head = re.sub(r'(property="og:image:alt" content=")[^"]*', r"\g<1>IELTS General Training course and mock tests", head)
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
