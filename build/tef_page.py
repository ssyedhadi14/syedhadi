#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-08
Purpose: Builds site/tef.html (TEF Canada preparation for NCLC 7 and above: key facts, NCLC score
         checker, module guides, videos, cheat sheets, study plan and FAQ). Content lives in
         build/tef_content.py. Uses site/pr-points-calculator.html as the shell for the shared head,
         nav and footer, and the IELTS page styles (ielts.css) plus a small tef.css.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/tef_page.py
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tef_content import NCLC, TARGET, FORMAT, MODULES, STUDY_PLAN, OFFICIAL, FAQ, RELATED  # noqa: E402

SITE = os.path.join(os.path.dirname(HERE), "site")
URL = "https://syedcreates.com/tef"
TITLE = "TEF Canada Preparation 2026: Score NCLC 7+ in Every Module"
DESC = ("TEF Canada prep for NCLC 7 and above: NCLC score checker, module tips, videos, one page cheat "
        "sheet PDFs for each module and an 8 week study plan.")
MODIFIED = "2026-12-08"
OG_IMG = "https://syedcreates.com/img/covers/og/tef.jpg"
V = "20261209a"
IELTS_CSS_V = "20261208g"
e = lambda x: html.escape(x, quote=True)


def jsonld():
    graph = [
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
         "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en",
         "datePublished": "2026-12-08", "dateModified": MODIFIED, "breadcrumb": {"@id": URL + "#breadcrumb"},
         "author": {"@id": "https://syedcreates.com/#person"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG},
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#key-facts .ix-answer"]}},
        {"@type": "Course", "@id": URL + "#course", "name": "TEF Canada preparation for NCLC 7 and above",
         "description": DESC, "url": URL, "inLanguage": "en", "isAccessibleForFree": True,
         "educationalLevel": "Intermediate to advanced French (B1 to B2)",
         "teaches": ["TEF Canada compréhension orale", "TEF Canada compréhension écrite", "TEF Canada expression écrite", "TEF Canada expression orale"],
         "provider": {"@type": "Organization", "name": "syedcreates.com", "url": "https://syedcreates.com/", "founder": {"@id": "https://syedcreates.com/#person"}},
         "author": {"@id": "https://syedcreates.com/#person"}, "image": OG_IMG, "dateModified": MODIFIED,
         "about": [{"@type": "Thing", "name": "TEF Canada"}, {"@type": "Thing", "name": "French language test preparation"}],
         "keywords": "TEF Canada, NCLC 7, TEF Canada score, TEF Canada preparation, TEF Canada cheat sheet",
         "coursePrerequisites": "Intermediate French (around CEFR B1 and above)",
         "syllabusSections": [{"@type": "Syllabus", "name": f'{m["name"]} ({m["en"]})', "description": m["intro"]} for m in MODULES],
         "hasPart": [{"@type": "LearningResource", "name": f'TEF Canada {m["en"]} cheat sheet', "learningResourceType": "Cheat sheet",
                      "encodingFormat": "application/pdf", "isAccessibleForFree": True,
                      "url": f'https://syedcreates.com/downloads/tef/tef-{m["id"]}-cheat-sheet.pdf'} for m in MODULES],
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "Free"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "P8W", "inLanguage": "en", "location": {"@type": "VirtualLocation", "url": URL}}},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Interview Prep", "item": "https://syedcreates.com/interview-prep"},
            {"@type": "ListItem", "position": 3, "name": "TEF Canada", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def hero():
    return '''<header class="page-hero ix-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/interview-prep">Interview Prep</a> / TEF Canada</div>
    <div class="ix-kick"><span class="ix-chip">Target NCLC 7+</span><span>Google sign-in</span><span>4 cheat sheet PDFs</span><span>16 videos</span><span>Updated Dec 2026</span></div>
    <h1 class="display">TEF Canada preparation <span class="tg1">for NCLC 7 and above</span></h1>
    <p>NCLC 7 in all four modules is the bare minimum worth aiming for: it unlocks the 50 point French bonus in Express Entry and the French-language draws. This page has the exact scores you need, a score checker, progress tracking with Google sign-in, a one page cheat sheet for each module, the best videos, the tips that move you past NCLC 7, and an 8 week plan.</p>
    <ol class="ix-start" aria-label="Start here in 3 steps">
      <li><span class="ix-start-n">1</span><div><b>Check your scores</b><small>Enter a mock or real result, see your NCLC and the gap to 7, and save it to track progress.</small><a class="btn ix-btn-main" href="#checker">Open score checker</a></div></li>
      <li><span class="ix-start-n">2</span><div><b>Fix the weakest module</b><small>Cheat sheet, videos, tips and a 4 week plan for each module.</small><a class="btn ix-btn-ghost" href="#resources">Open resources</a></div></li>
      <li><span class="ix-start-n">3</span><div><b>Follow the 8 week plan</b><small>From baseline mock to booking the test.</small><a class="btn ix-btn-ghost" href="#plan">See the plan</a></div></li>
    </ol>
    <ul class="ix-hero-stats">
      <li><b>4</b><span>module guides</span></li>
      <li><b>4</b><span>one page PDFs</span></li>
      <li><b>16</b><span>prep videos</span></li>
      <li><b>8</b><span>week study plan</span></li>
    </ul>
  </div>
</header>

<div class="ix-tabs" id="ix-tabs"><div class="wrap"><nav aria-label="TEF Canada sections">
  <a href="#dashboard">My progress</a><a href="#key-facts">Key facts</a><a href="#checker">Score checker</a><a href="#modules">Modules</a><a href="#resources">Resources</a><a href="#plan">Study plan</a><a href="#official">Official material</a><a href="#faq">FAQ</a>
</nav></div></div>
'''



def dashboard():
    skills = "".join(f'<div class="tf-skill" data-skill="{m["id"]}"><span>{e(m["en"])}</span><b>-</b><small>No score yet</small></div>' for m in MODULES)
    return '''<section class="bx-sec ix-sec" id="dashboard">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Your progress</p><h2>My TEF Canada progress</h2><p>Sign in with Google to save every score you check, tick off the study plan and the module action plans, and see your NCLC level climb towards 7 on a chart. It works on any device, and it is the same sign-in as the IELTS page.</p></div>
    <div class="ix-guest" id="ix-guest">
      <div class="ix-guest-txt">
        <b>Sign in with Google to track your progress</b>
        <p class="ix-checking-txt">Checking your sign-in...</p>
        <ul class="ix-guest-list">
          <li>Save mock and real test scores and see your NCLC level for each module over time</li>
          <li>See your lowest module and how many points it needs to reach NCLC 7</li>
          <li>Tick off the 8 week plan and the action plan for each module</li>
          <li>Count down to your test date and keep track of videos and cheat sheets</li>
        </ul>
        <small>Free. All tips, videos, cheat sheets and the score checker stay open to everyone; sign-in is only for saving progress. <a href="/privacy#s-tef">How your data is used</a>.</small>
      </div>
      <div class="ix-guest-btn"><div class="ix-gsi-host" id="ix-gsi"></div><p class="ix-gate-msg" id="ix-guest-msg" aria-live="polite"></p></div>
    </div>
    <div class="ix-account" id="ix-account" hidden>
      <div class="ix-acc-in"><img id="ix-avatar" alt="" width="40" height="40" referrerpolicy="no-referrer" hidden><div class="ix-acc-txt"><b id="ix-uname"></b><small id="ix-uemail"></small></div><span id="ix-sync" class="ix-sync"></span>
        <label class="ix-target">Test date <input type="date" id="tf-date"></label>
        <div class="ix-acc-btns"><button type="button" class="ix-x" id="ix-signout">Sign out</button><button type="button" class="ix-link-btn" id="ix-delete">Delete my TEF data</button></div></div>
    </div>
    <div class="tf-dash" id="ix-dash" hidden>
      <div class="ix-overall tf-overall"><span>Lowest NCLC, latest scores</span><b id="tf-low">-</b><small id="tf-low-note">Save a score to see where you stand</small></div>
      <div class="tf-skills" id="tf-skills">''' + skills + '''</div>
      <div class="ix-meters tf-meters">
        <div><span>8 week study plan</span><b id="tf-m-plan">0 / 5</b><i><em id="tf-b-plan"></em></i></div>
        <div><span>Module action plans</span><b id="tf-m-act">0 / 16</b><i><em id="tf-b-act"></em></i></div>
        <div><span>Videos watched</span><b id="tf-m-vid">0 / 16</b><i><em id="tf-b-vid"></em></i></div>
        <div><span>Cheat sheets downloaded</span><b id="tf-m-pdf">0 / 4</b><i><em id="tf-b-pdf"></em></i></div>
        <p class="tf-count" id="tf-count">Add your test date above to see a countdown.</p>
      </div>
      <div class="ix-chartbox tf-chartbox"><div class="ix-chart-h"><h3>NCLC level by module</h3><div class="ix-legend" id="ix-legend"></div></div><div class="ix-chart" id="ix-chart"></div></div>
      <div class="ix-history tf-history"><h3>Saved scores</h3><ol id="tf-history"><li class="ix-empty">No scores saved yet. Use the score checker below and press Save.</li></ol></div>
    </div>
  </div>
</section>
'''

def key_facts():
    fmt = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in FORMAT)
    r = lambda t: f"{t[0]} to {t[1]}"
    rows = "".join(f'<tr{" class=tf-hl" if n == 7 else ""}><th scope="row">NCLC {n}{" (target)" if n == 7 else ""}</th><td>{r(co)}</td><td>{r(ce)}</td><td>{r(ee)}</td><td>{r(eo)}</td></tr>'
                   for n, co, ce, ee, eo in NCLC)
    return f'''<section class="bx-sec ix-sec" id="key-facts">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Key facts</p><h2>TEF Canada at a glance</h2><p>The short answers people search for most, with the official numbers from IRCC and the test maker.</p></div>
    <div class="ix-facts">
      <div class="ix-fact"><h3>What is TEF Canada?</h3><p class="ix-answer">TEF Canada is the French test IRCC accepts for permanent residence and citizenship, run by Le français des affaires of the CCI Paris Île-de-France. For immigration you take four modules on one day, each scored from 0 to 699 and converted to an NCLC level.</p></div>
      <div class="ix-fact"><h3>Why is NCLC 7 the minimum target?</h3><p class="ix-answer">NCLC 7 in all four modules adds 50 CRS points in Express Entry if your English is CLB 5 or higher (25 points otherwise), qualifies you for French-language category draws, and meets the Federal Skilled Worker minimum when French is your first language.</p>
        <p class="ix-fact-sub">One module below NCLC 7 and the bonus is gone, so your weakest module sets your result.</p></div>
      <div class="ix-fact ix-fact-wide"><h3>How long is the test?</h3><p class="ix-answer">About 2 hours 55 minutes on one day. Listening and reading are multiple choice; writing is typed on a computer; speaking is a live conversation with an examiner.</p>
        <div class="ix-tablewrap"><table class="ix-table"><caption class="sr-only">TEF Canada test format</caption><thead><tr><th scope="col">Module</th><th scope="col">Time</th><th scope="col">What you do</th></tr></thead><tbody>{fmt}</tbody></table></div>
        <p class="ix-note">In listening and reading a right answer scores 1 and a wrong or blank answer scores 0, so never leave a question empty. Citizenship applicants take only listening and speaking.</p></div>
      <div class="ix-fact ix-fact-wide"><h3>What score do I need for NCLC 7?</h3><p class="ix-answer">At least 434 out of 699 in listening and in reading, 428 in writing and 456 in speaking, for tests taken from 11 December 2023.</p>
        <div class="ix-tablewrap"><table class="ix-table tf-nclc"><caption>TEF Canada scores to NCLC levels (IRCC)</caption><thead><tr><th scope="col">Level</th><th scope="col">Listening (CO)</th><th scope="col">Reading (CE)</th><th scope="col">Writing (EE)</th><th scope="col">Speaking (EO)</th></tr></thead><tbody>{rows}</tbody></table></div>
        <p class="ix-note">In your Express Entry profile, enter the "Équivalence ancien score" (previous score equivalency) printed on your certificate for each ability, as IRCC instructs. Results are valid for 2 years.</p></div>
    </div>
  </div>
</section>
'''


def checker():
    fields = "".join(
        f'<label class="tf-in"><span><b>{e(m["en"])}</b> <small>{e(m["name"])} ({m["code"]})</small></span>'
        f'<input type="number" inputmode="numeric" min="0" max="699" step="1" placeholder="0 to 699" data-tf="{m["id"]}" aria-describedby="tf-out-{m["id"]}">'
        f'<output id="tf-out-{m["id"]}" class="tf-out" aria-live="polite"></output></label>' for m in MODULES)
    data = json.dumps({"nclc": [[n, co[0], ce[0], ee[0], eo[0]] for n, co, ce, ee, eo in NCLC], "target": TARGET})
    return f'''<section class="bx-sec ix-sec" id="checker">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Score checker</p><h2>Am I at NCLC 7 yet?</h2><p>Type your TEF Canada scores out of 699, from a real result or a scored mock test. You get the NCLC level for each module, how many points you are from NCLC 7, and what it means for your CRS bonus. The check runs in your browser; press Save to keep the scores in your account and track them over time.</p></div>
    <div class="tf-check" data-tf-table='{data}'>
      <div class="tf-fields">{fields}</div>
      <div class="tf-side"><div class="tf-sum" id="tf-sum" aria-live="polite"><b>Enter at least one score</b><span>Your weakest module decides whether you get the French bonus.</span></div>
        <div class="tf-save"><label>These scores are from <select id="tf-kind"><option value="mock">a mock test</option><option value="real">a real TEF Canada test</option></select></label><button type="button" class="btn ix-btn-main" id="tf-save" disabled>Save to my progress</button><p class="tf-save-msg" id="tf-save-msg" aria-live="polite"></p></div></div>
    </div>
  </div>
</section>
'''


def modules():
    cards = "".join(
        f'<article class="tf-mod"><span class="ix-tag">{e(m["meta"])}</span><h3>{e(m["en"])} <small>{e(m["name"])}</small></h3>'
        f'<p>{e(m["intro"])}</p><ul class="ix-mini">' + "".join(f"<li>{e(a)}: {e(b)}</li>" for a, b in m["parts"]) + '</ul>'
        f'<p class="tf-need">NCLC 7 needs <b>{e(m["target"])}</b></p><a class="ix-link" href="#resources" data-res-open="{m["id"]}">Tips, videos and cheat sheet</a></article>'
        for m in MODULES)
    return f'''<section class="bx-sec ix-sec" id="modules">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Modules</p><h2>The four modules and what each one tests</h2><p>Each module has its own score and its own NCLC level. Know the parts so you know where marks are won and lost.</p></div>
    <div class="tf-mods">{cards}</div>
  </div>
</section>
'''


def yt(v):
    return (f'<button type="button" class="ix-yt" data-yt="{v["id"]}" aria-label="Play video: {e(v["t"])} by {e(v["c"])}">'
            f'<span class="ix-yt-media"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="ix-yt-play" aria-hidden="true"></span></span>'
            f'<span class="ix-yt-t">{e(v["t"])}</span><span class="ix-yt-c">{e(v["c"])}</span></button>')


def resources():
    tabs = "".join(f'<button type="button" role="tab" id="res-tab-{m["id"]}" aria-controls="res-{m["id"]}" aria-selected="{"true" if i == 0 else "false"}" data-res="{m["id"]}">{e(m["en"])}</button>' for i, m in enumerate(MODULES))
    panels = []
    for i, m in enumerate(MODULES):
        li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
        plan = "".join(f'<li><span class="ix-res-day">{e(a)}</span><div><p>{e(b)}</p>{tick(m["id"] + ":" + str(j))}</div></li>' for j, (a, b) in enumerate(m["plan"]))
        panels.append(f'''      <div class="ix-res-panel" id="res-{m["id"]}" role="tabpanel" aria-labelledby="res-tab-{m["id"]}"{"" if i == 0 else " hidden"}>
        <p class="ix-res-intro"><span class="ix-tag">{e(m["meta"])}</span> {e(m["intro"])}</p>
        <a class="ix-cheat" href="/downloads/tef/tef-{m["id"]}-cheat-sheet.pdf" download data-track="tef_cheatsheet_{m["id"]}"><span class="ix-cheat-ic" aria-hidden="true">PDF</span><span><b>{e(m["en"])} cheat sheet</b><small>One page: format, NCLC 7 score, tips, traps, French phrases and a 7 day plan</small></span><span class="ix-cheat-dl">Download</span></a>
        <h3>Watch</h3>
        <div class="ix-yt-grid">{"".join(yt(v) for v in m["videos"])}</div>
        <div class="ix-res-cols">
          <div class="ix-res-box"><h3>NCLC 7+ tips</h3><ul class="ix-res-list">{li(m["tips"])}</ul></div>
          <div class="ix-res-box"><h3>Smart tricks</h3><ul class="ix-res-list ix-res-hacks">{li(m["hacks"])}</ul></div>
        </div>
        <div class="ix-res-cols">
          <div class="ix-res-box"><h3>{e(m["phrases_title"])}</h3><ul class="ix-res-list tf-fr" lang="fr">{li(m["phrases"])}</ul></div>
          <div class="ix-res-box"><h3>Traps that cost points</h3><ul class="ix-res-list tf-no">{li(m["traps"])}</ul></div>
        </div>
        <div class="ix-res-box ix-res-plan"><h3>{e(m["en"])} action plan</h3><ol>{plan}</ol></div>
      </div>''')
    return f'''<section class="bx-sec ix-sec" id="resources">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Resources</p><h2>Cheat sheets, videos, NCLC 7+ tips and an action plan for each module</h2><p>Pick a module. Each one has a one page PDF cheat sheet, four videos with full examples or mock tests, the tips that matter most to clear NCLC 7, useful French phrases, the traps that cost points, and a 4 week action plan.</p></div>
    <div class="ix-res-tabs" role="tablist" aria-label="Choose a module">{tabs}</div>
{chr(10).join(panels)}
    <p class="ix-note">Videos are made by third parties and load only when you press play. Check that any tip matches the current test format from Le français des affaires.</p>
  </div>
</section>
'''


def tick(k):
    return f'<button type="button" class="tf-tick" data-tick="{k}" aria-pressed="false"><span aria-hidden="true"></span>Mark done</button>'


def plan():
    lis = "".join(f'<li><span class="ix-res-day">{e(a)}</span><div><p><b>{e(b)}.</b> {e(c)}</p>{tick("w:" + str(i))}</div></li>' for i, (a, b, c) in enumerate(STUDY_PLAN))
    return f'''<section class="bx-sec ix-sec" id="plan">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Study plan</p><h2>An 8 week plan to NCLC 7</h2><p>For someone already at around B1 to B2 in French, with 1 to 2 hours a day. If you are below B1, spend a few months on general French first, then start week 1. Sign in to tick off each stage.</p></div>
    <div class="ix-res-box ix-res-plan"><ol>{lis}</ol></div>
  </div>
</section>
'''


def official():
    cards = "".join(f'<li><a href="{u}" target="_blank" rel="noopener"><b>{e(t)}</b><small>{e(d)}</small></a></li>' for u, t, d in OFFICIAL)
    return f'''<section class="bx-sec ix-sec" id="official">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Official material</p><h2>Free official sample papers and rules</h2><p>Practise on the real format from the test maker, and check the rules with IRCC before you book. Links open in a new tab.</p></div>
    <ul class="tf-links">{cards}</ul>
  </div>
</section>
'''


def faq():
    items = "\n".join(f"      <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    return f'''<section class="bx-sec ix-sec" id="faq">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">FAQ</p><h2>Questions about TEF Canada and NCLC 7</h2></div>
    <div class="ix-faq">
{items}
    </div>
    <p class="ix-note">Also preparing in English? Try the <a href="/ielts">IELTS General Training course and mock tests</a>, compare tests in the <a href="/pte-tef-preparation-guide">PTE, IELTS General and TEF Canada guide</a>, and check your total with the <a href="/pr-points-calculator">Canada CRS calculator</a>.</p>
  </div>
</section>
'''


def related():
    lis = "".join(f'<li><a href="{h}"><span class="il-rel-k">{k}</span><span class="il-rel-t">{t}</span></a></li>' for h, k, t in RELATED)
    return ('<section class="bx-sec il-rel" data-il="related">\n  <div class="wrap">\n    <h2 class="il-rel-h" id="il-keep-reading">Keep reading</h2>\n'
            f'    <ul class="il-rel-list">{lis}</ul>\n  </div>\n</section><!--/il-->\n')


def main():
    t = open(os.path.join(SITE, "pr-points-calculator.html"), encoding="utf-8").read()
    head = t[:t.index("</head>")]
    head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
    head = head.replace("https://syedcreates.com/pr-points-calculator", URL)
    for k in ('property="og:title"', 'name="twitter:title"'):
        head = re.sub(r'(' + k + r' content=")[^"]*', lambda m: m.group(1) + TITLE, head)
    for k in ('property="og:description"', 'name="twitter:description"'):
        head = re.sub(r'(' + k + r' content=")[^"]*', lambda m: m.group(1) + DESC, head)
    for k in ('property="og:image"', 'name="twitter:image"'):
        head = re.sub(r'(' + k + r' content=")[^"]*', lambda m: m.group(1) + OG_IMG, head)
    head = re.sub(r'(property="og:image:alt" content=")[^"]*', r"\g<1>TEF Canada preparation for NCLC 7 and above", head)
    head = re.sub(r'<link rel="stylesheet" href="/assets/pr-calculator\.css[^"]*">',
                  f'<link rel="stylesheet" href="/assets/ielts.css?v={IELTS_CSS_V}">\n<link rel="stylesheet" href="/assets/tef.css?v={V}">', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(), head, count=1, flags=re.S)
    assert "pr-points" not in head and "pr-calculator" not in head, "template leftovers in head"

    top = t[t.index("<body"):t.index("</nav>") + len("</nav>")].replace('data-page="salarycalc"', 'data-page="tool_tef"')
    footer = t[t.index('<footer class="site-foot">'):t.index("</footer>") + len("</footer>")]
    common = re.search(r'<script src="/assets/common\.js[^"]*"></script>', t).group(0)
    search = re.search(r'<script src="/assets/search\.js[^"]*" defer></script>', t).group(0)
    body = hero() + '\n<main id="main">\n' + dashboard() + key_facts() + checker() + modules() + resources() + plan() + official() + faq() + related() + "</main>\n"
    out = (head + "</head>\n" + top + "\n" + body + footer + "\n" + common + "\n" + search +
           f'\n<script src="/assets/tef.js?v={V}" defer></script>\n<script src="/assets/tef-cloud.js?v={V}" defer></script>\n</body>\n</html>\n')
    assert "—" not in out.split("</head>", 1)[1].split("<footer")[0], "em dash in page body"
    open(os.path.join(SITE, "tef.html"), "w", encoding="utf-8").write(out)
    print("wrote site/tef.html", len(out), "bytes")


if __name__ == "__main__":
    main()
