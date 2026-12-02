#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-02
# Purpose: Build site/pte-tef-preparation-guide.html, a preparation guide for PTE Academic (Australia),
#          PTE Core (Canada, English) and TEF Canada (Canada, French), from the salary-calculator page template.
#          Facts checked on 2 Dec 2026 against Home Affairs, IRCC, Pearson and Le francais des affaires pages.
# Owner: Syed Hadi
# Usage: python3 build/pte_tef_guide_build.py   (cover: python3 build/covers/render.py pte-tef-preparation-guide)
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
sys.path.insert(0, os.path.join(ROOT, "build"))
from pr_calculator_build import FLAG_AU, FLAG_CA, PLAY  # noqa: E402

SLUG = "pte-tef-preparation-guide"
URL = "https://syedcreates.com/" + SLUG
TODAY = "2026-12-02"
TITLE = "PTE Academic, PTE Core and TEF Canada Preparation Guide 2026"
DESC = ("PTE Academic, PTE Core or TEF Canada? The exact scores for each Australia and Canada PR points level, test formats, fees in India and a study plan.")
esc = lambda s: html.escape(s, quote=True)
FLAG_FR = ('<svg class="pr-flag" viewBox="0 0 60 30" aria-hidden="true"><rect width="20" height="30" fill="#002395"/>'
           '<rect x="20" width="20" height="30" fill="#fff"/><rect x="40" width="20" height="30" fill="#ed2939"/></svg>')
HA = "https://immi.homeaffairs.gov.au"
IR = "https://www.canada.ca/en/immigration-refugees-citizenship"


def tbl(head, rows, cls=""):
    th = "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join((f"<th scope=\"row\">{esc(str(c))}</th>" if i == 0 else f"<td>{esc(str(c))}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="tp-tw"><table class="tp-table {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def ul(items):
    return '<ul class="tp-list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def qtypes(groups):
    out = '<div class="tp-qgrid">'
    for name, meta, items in groups:
        out += f'<div class="tp-qcol"><b>{esc(name)}</b><small>{esc(meta)}</small><ol>' + "".join(f"<li>{i}</li>" for i in items) + "</ol></div>"
    return out + "</div>"


def links(items):
    return '<ul class="pr-links">' + "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a></li>' for t, u in items) + "</ul>"


# ---------- tables (sources in the comments) ----------
# Home Affairs English pages and Pearson "New DHA visa requirements" (tests taken on or after 7 August 2025)
DHA_PTE = tbl(["English level", "Listening", "Reading", "Speaking", "Writing", "Points test"],
              [["Competent", 47, 48, 54, 51, "0 (minimum to apply)"],
               ["Proficient", 58, 59, 76, 69, "+10"],
               ["Superior", 69, 70, 88, 85, "+20"]])
DHA_OLD = tbl(["English level", "Each skill (test taken on or before 6 Aug 2025)"],
              [["Competent", 50], ["Proficient", 65], ["Superior", 79]])
# IRCC language test equivalency charts, PTE Core
CORE_CLB = tbl(["CLB", "Reading", "Writing", "Listening", "Speaking"],
               [["10", "88-90", "90", "89-90", "89-90"], ["9", "78-87", "88-89", "82-88", "84-88"],
                ["8", "69-77", "79-87", "71-81", "76-83"], ["7", "60-68", "69-78", "60-70", "68-75"],
                ["6", "51-59", "60-68", "50-59", "59-67"], ["5", "42-50", "51-59", "39-49", "51-58"],
                ["4", "33-41", "41-50", "28-38", "42-50"]])
# IRCC charts, TEF Canada tests taken after 10 December 2023
TEF_NCLC = tbl(["NCLC", "Reading (CE)", "Writing (EE)", "Listening (CO)", "Speaking (EO)"],
               [["10", "546-699", "558-699", "546-699", "556-699"], ["9", "503-545", "512-557", "503-545", "518-555"],
                ["8", "462-502", "472-511", "462-502", "494-517"], ["7", "434-461", "428-471", "434-461", "456-493"],
                ["6", "393-433", "379-427", "393-433", "422-455"], ["5", "352-392", "330-378", "352-392", "387-421"],
                ["4", "306-351", "268-329", "306-351", "328-386"]])
GLANCE = tbl(["", "PTE Academic", "PTE Core", "TEF Canada"], [
    ["Use it for", "Australia skilled visas (189, 190, 491), study", "Canada PR in English: Express Entry, PNP, citizenship", "Canada PR in French, French bonus points, citizenship"],
    ["Who runs it", "Pearson", "Pearson", "Le français des affaires, CCI Paris Île-de-France"],
    ["Format", "Computer at a test centre, 3 parts, 22 question types", "Computer at a test centre, 3 parts, 19 question types", "4 sections on the same day, on computer at Alliance Française centres in India"],
    ["Length", "About 2 hours", "About 2 hours", "About 2 hours 55 minutes"],
    ["Scores", "10 to 90 per skill", "10 to 90 per skill, mapped to CLB", "0 to 699 per section, mapped to NCLC 1 to 12"],
    ["Results", "Usually 2 days, at most 5", "Usually about 48 hours, sent to IRCC", "A few weeks, ask your centre"],
    ["Valid for", "2 years (Pearson). Home Affairs: taken within 3 years before your invitation", "2 years", "2 years"],
    ["Fee in India", "INR 18,900 incl. GST", "INR 18,900 incl. GST", "INR 26,000 incl. GST for all 4 sections"],
], "tp-glance")

# ---------- videos (IDs checked 2 Dec 2026) ----------
VIDEOS = [
    ("C5sO7wDrK6I", "Summarize Group Discussion: everything you need to know", "Pearson", "2025-07-15",
     "Pearson explains the newer PTE Academic speaking task: a three-person discussion, then a two-minute summary."),
    ("pJzKTGXwbTU", "PTE Academic speaking: Respond to a Situation", "Pearson", "2025-09-15",
     "The second task added on 7 August 2025, with what the scorer listens for."),
    ("dQJXv9fFEQQ", "All you need to know about PTE Core", "Pearson", "2024-08-19",
     "Pearson's webinar on the PTE Core format, question types and CLB scoring for Canada."),
    ("bofr3MpMMlQ", "TEF Canada presentation (English)", "Le français des affaires, CCI Paris Île-de-France", "2021-06-02",
     "The test maker walks through the four TEF Canada sections. The NCLC score tables changed in December 2023."),
    ("k1vo_hlV-wQ", "Préparer l'épreuve de Compréhension écrite du TEF", "Le français des affaires, CCI Paris Île-de-France", "2023-10-27",
     "Official workshop on the TEF reading section, in French, with strategies for each part."),
    ("TMEw0m1kCvU", "TEF Canada: full speaking test simulation", "PrepMyFrench", "2022-10-28",
     "A complete Expression orale simulation, sections A and B, made with Le français des affaires."),
]


def vcard(v):
    vid, title, ch, date, desc = v
    t = esc(title)
    return (f'<article class="yt-card reveal"><div class="yt-frame" data-id="{vid}" data-title="{t}" role="button" tabindex="0" aria-label="Play video: {t}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{t}, video thumbnail" width="480" height="360" loading="lazy" decoding="async">{PLAY}</div>'
            f'<div class="yt-body"><small>{esc(ch)}</small><b>{t}</b><p>{esc(desc)}</p></div></article>')


SOURCES = [
    ("Home Affairs: English language requirements (competent, proficient, superior)", HA + "/help-support/meeting-our-requirements/english-language"),
    ("Home Affairs: points table for subclass 189, 190 and 491", HA + "/visas/getting-a-visa/visa-listing/skilled-independent-189/points-table"),
    ("Pearson: PTE Academic updates from 7 August 2025", "https://www.pearsonpte.com/pte-updates-2025/"),
    ("Pearson: new Home Affairs score requirements for PTE Academic", "https://www.pearsonpte.com/articles/new-dha-visa-requirements-for-pte-academic/"),
    ("Pearson: PTE Core test format", "https://www.pearsonpte.com/pte-core/test-format/"),
    ("Pearson: PTE Core scores and CLB levels", "https://www.pearsonpte.com/pte-core/scores"),
    ("IRCC: language test equivalency charts", IR + "/corporate/publications-manuals/operational-bulletins-manuals/standard-requirements/language-requirements/test-equivalency-charts.html"),
    ("IRCC: Express Entry language test results", IR + "/services/immigrate-canada/express-entry/documents/language-requirements/language-testing.html"),
    ("IRCC: CRS criteria", IR + "/services/immigrate-canada/express-entry/check-score/crs-criteria.html"),
    ("Le français des affaires: TEF Canada presentation", "https://www.lefrancaisdesaffaires.fr/en/candidate/test-evaluation-francais/tef-canada/presentation/"),
    ("Le français des affaires: understand your TEF Canada results", "https://www.lefrancaisdesaffaires.fr/en/candidate/test-evaluation-francais/tef-canada/results"),
]

FAQ = [
    ("Can I use PTE Academic for Canada PR?",
     "No. For Express Entry and other permanent residence programs IRCC accepts PTE Core, IELTS General Training and CELPIP General for English. PTE Academic is for study and for Australian visas."),
    ("Can I use PTE Core for Australia?",
     "No. Home Affairs accepts PTE Academic, not PTE Core. Book the version that matches the country you are applying to."),
    ("What PTE Academic score do I need for 20 points in Australia?",
     "Superior English, which needs at least 69 in listening, 70 in reading, 88 in speaking and 85 in writing for a test taken on or after 7 August 2025. Proficient English (10 points) needs 58, 59, 76 and 69."),
    ("Is my PTE result from before 7 August 2025 still valid for Australia?",
     "It can be. Home Affairs accepts results from tests taken on or before 6 August 2025 under the old scores (50, 65 and 79 in each skill) until 6 August 2028, depending on the visa. For the points test, the test must also be within 3 years before your invitation."),
    ("What PTE Core score is CLB 9?",
     "Reading 78, writing 88, listening 82 and speaking 84 or higher. IRCC converts each skill on its own, so one weak skill sets your level for that ability only."),
    ("What TEF Canada score is NCLC 7?",
     "For tests taken after 10 December 2023: reading 434, writing 428, listening 434 and speaking 456 or higher. NCLC 7 in all four abilities also unlocks the French bonus in the CRS."),
    ("How many CRS points does French add?",
     "NCLC 7 or higher in all four French abilities adds 50 points if your English is CLB 5 or higher in all four, or 25 points if it is CLB 4 or lower or you have no English test. French skills can also make you eligible for French-language category draws, which have had much lower cut-offs."),
    ("How long does it take to prepare?",
     "For PTE, most people who already use English at work need 3 to 6 weeks of focused practice on the format. For TEF Canada, someone starting from zero French usually needs many months of study to reach NCLC 7, so start early and take a mock test before you book."),
]


def build():
    tpl = open(os.path.join(SITE, "salary-calculator.html"), encoding="utf-8").read()
    head = tpl[:tpl.find("</head>")]
    head = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\n?', "", head, flags=re.S)
    head = re.sub(r"<title>.*?</title>", f"<title>{esc(TITLE)}</title>", head, flags=re.S)
    img = f"https://syedcreates.com/img/covers/og/{SLUG}.jpg"
    for pat, v in [(r'(<meta name="description" content=")[^"]*', DESC), (r'(<meta property="og:description" content=")[^"]*', DESC),
                   (r'(<meta name="twitter:description" content=")[^"]*', DESC), (r'(<meta property="og:title" content=")[^"]*', TITLE),
                   (r'(<meta name="twitter:title" content=")[^"]*', TITLE), (r'(<meta property="og:url" content=")[^"]*', URL),
                   (r'(<link rel="canonical" href=")[^"]*', URL), (r'(<link rel="alternate" hreflang="[^"]*" href=")[^"]*', URL),
                   (r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', img),
                   (r'(<meta property="og:image:alt" content=")[^"]*', "PTE Academic, PTE Core and TEF Canada preparation guide")]:
        head = re.sub(pat, lambda m: m.group(1) + esc(v), head)
    head = re.sub(r'<meta property="og:type" content="[^"]*"', '<meta property="og:type" content="article"', head)
    head = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', "", head)
    head = re.sub(r"<style>.*?</style>\n?", "", head, flags=re.S)
    head = re.sub(r'<script[^>]*salary[^>]*></script>\n?', "", head)

    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": URL + "#article", "headline": TITLE, "description": DESC, "url": URL, "image": img,
         "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en",
         "author": {"@id": "https://syedcreates.com/#person"}, "publisher": {"@id": "https://syedcreates.com/#person"},
         "mainEntityOfPage": {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "isPartOf": {"@id": "https://syedcreates.com/#website"}, "breadcrumb": {"@id": URL + "#breadcrumb"}},
         "about": [{"@type": "Thing", "name": "PTE Academic"}, {"@type": "Thing", "name": "PTE Core"}, {"@type": "Thing", "name": "TEF Canada"}]},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "PR points calculator", "item": "https://syedcreates.com/pr-points-calculator"},
            {"@type": "ListItem", "position": 3, "name": "PTE and TEF preparation guide", "item": URL}]},
        *[{"@type": "VideoObject", "name": t, "description": d, "uploadDate": dt, "thumbnailUrl": f"https://i.ytimg.com/vi/{v}/hqdefault.jpg",
           "embedUrl": f"https://www.youtube-nocookie.com/embed/{v}", "contentUrl": f"https://www.youtube.com/watch?v={v}",
           "author": {"@type": "Organization", "name": c}} for v, t, c, dt, d in VIDEOS],
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]}
    head += ('<link rel="stylesheet" href="/assets/pr-calculator.css?v=20261202a">\n'
             '<link rel="stylesheet" href="/assets/test-prep.css?v=20261202a">\n'
             '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False, separators=(",", ":")) + "</script>\n")
    body_open = tpl[tpl.find("</head>"):tpl.find('<header class="page-hero')]
    if '<header class="page-hero' not in tpl:
        body_open = tpl[tpl.find("</head>"):tpl.find("<main")]
    foot = tpl[tpl.find('<footer class="site-foot">'):]
    foot = re.sub(r'<script[^>]*salary-calculator[^>]*></script>\n?', "", foot)
    foot = re.sub(r'<script[^>]*(jspdf|html2canvas|quotes)[^>]*></script>\n?', "", foot)
    foot = foot.replace("</body>", '<script src="/assets/test-prep.js?v=20261202a" defer></script>\n</body>')

    faq_html = "".join(f'<details class="pr-faq"><summary><h3>{esc(q)}</h3></summary><p>{esc(a)}</p></details>' for q, a in FAQ)

    main = f'''<header class="page-hero tp-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/pr-points-calculator">PR points calculator</a> / PTE and TEF guide</div>
    <div class="tp-kick"><span class="tp-chip">Updated 2 Dec 2026</span><span>Home Affairs scores from 7 Aug 2025</span><span>IRCC CLB and NCLC tables</span></div>
    <h1 class="display">PTE Academic, PTE Core and <span class="tg1">TEF Canada</span> preparation guide</h1>
    <p class="lede">Which test you need, the exact score for each points level, what is in each section, what it costs in India and how to prepare. Every score table on this page comes from Home Affairs, IRCC, Pearson or the TEF test maker.</p>
    <nav class="tp-jump" aria-label="On this page"><a href="#which">Which test</a><a href="#pte-academic">PTE Academic</a><a href="#pte-core">PTE Core</a><a href="#tef">TEF Canada</a><a href="#plan">Study plan</a><a href="#videos">Videos</a><a href="#faq">FAQ</a></nav>
  </div>
</header>

<section class="bx-sec" id="which" aria-labelledby="which-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Start here</span><h2 id="which-t" class="display">Which test do <span class="t1">you</span> need?</h2><p>The PTE tests are not interchangeable. Book the one the visa office accepts, or your score will not count.</p></div>
  <div class="tp-pick">
    <a class="tp-pickc reveal" href="#pte-academic">{FLAG_AU}<b>Australia PR</b><span>PTE Academic</span><p>Home Affairs accepts PTE Academic for skilled visas. English earns up to 20 points.</p></a>
    <a class="tp-pickc reveal" href="#pte-core">{FLAG_CA}<b>Canada PR in English</b><span>PTE Core</span><p>IRCC accepts PTE Core, IELTS General Training or CELPIP. Not PTE Academic.</p></a>
    <a class="tp-pickc reveal" href="#tef">{FLAG_FR}<b>Canada PR in French</b><span>TEF Canada</span><p>Or TCF Canada. French adds up to 50 CRS points and opens French-language draws.</p></a>
  </div>
  <h3 class="tp-h3 reveal">The three tests at a glance</h3>
  <p class="tp-swipe">Swipe the table sideways to compare all three tests.</p>
  {GLANCE}
  <p class="tp-note">Fees as published for India in 2026: the PTE price is the same at every Indian test centre, and Alliance Française centres list INR 26,000 for TEF Canada from 1 January 2026. Prices change, so check at checkout.</p>
</div></section>

<section class="bx-sec tp-sec" id="pte-academic" aria-labelledby="pa-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">{FLAG_AU} For Australia</span><h2 id="pa-t" class="display">PTE Academic</h2><p>A computer-based test of about two hours in three parts, scored by AI with human checks on some answers. Since 7 August 2025 it has two extra speaking tasks and new Home Affairs score requirements.</p></div>
  <h3 class="tp-h3">Scores you need for the points test</h3>
  <p>Your lowest skill decides your level. These apply to tests taken on or after 7 August 2025.</p>
  {DHA_PTE}
  <div class="tp-two">
    <div><h4 class="tp-h4">Taken your test before 7 August 2025?</h4><p>The old requirement was the same score in every skill. Home Affairs accepts these results until 6 August 2028, depending on the visa, as long as the test is within 3 years before your invitation.</p>{DHA_OLD}</div>
    <div><h4 class="tp-h4">What the points mean</h4>{ul([
        "Competent English is the minimum to apply and earns 0 points.",
        "Proficient adds 10 points. Superior adds 20, the biggest single jump most applicants can still make.",
        "Speaking (88) and writing (85) are usually what stop people reaching Superior, so plan your practice around them.",
        'Not sure where you stand? Check your score in the <a href="/pr-points-calculator#australia">Australia PR points calculator</a>.'])}</div>
  </div>
  <h3 class="tp-h3">What is in the test</h3>
  {qtypes([
    ("Part 1: Speaking and Writing", "The longest part", ["Personal introduction (not scored)", "Read Aloud", "Repeat Sentence", "Describe Image", "Re-tell Lecture", "Answer Short Question", "<b>Summarize Group Discussion</b> (new)", "<b>Respond to a Situation</b> (new)", "Summarize Written Text", "Write Essay"]),
    ("Part 2: Reading", "5 question types", ["Reading and Writing: Fill in the Blanks", "Multiple Choice, Multiple Answers", "Re-order Paragraphs", "Reading: Fill in the Blanks", "Multiple Choice, Single Answer"]),
    ("Part 3: Listening", "8 question types", ["Summarize Spoken Text", "Multiple Choice, Multiple Answers", "Fill in the Blanks", "Highlight Correct Summary", "Multiple Choice, Single Answer", "Select Missing Word", "Highlight Incorrect Words", "Write from Dictation"]),
  ])}
  <div class="tp-tips reveal"><b>How to prepare for PTE Academic</b>{ul([
    "Learn the format first. Many tasks score more than one skill, so Read Aloud and Repeat Sentence feed your speaking and reading or listening scores.",
    "Speak at an even pace without long pauses. The scorer rewards fluency and pronunciation over perfect content.",
    "For Summarize Group Discussion, note each speaker's main point and where they disagree, then cover all three in your two minutes.",
    "For Respond to a Situation, answer the situation directly in a polite, natural tone. Do not read out a memorised template.",
    "Write from Dictation and Repeat Sentence are high value. Practise them daily.",
    "Take at least one Pearson Scored Practice Test before booking. It is marked by the same scoring engine as the real test."])}</div>
</div></section>

<section class="bx-sec tp-sec tp-alt" id="pte-core" aria-labelledby="pc-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">{FLAG_CA} For Canada, in English</span><h2 id="pc-t" class="display">PTE Core</h2><p>A two-hour general English test that IRCC has accepted for economic immigration and citizenship since early 2024. The content is everyday and workplace English, not academic. Scores are sent to IRCC automatically.</p></div>
  <h3 class="tp-h3">PTE Core scores and CLB levels</h3>
  <p>IRCC converts each skill on its own. Your overall score is not used.</p>
  {CORE_CLB}
  <div class="tp-two">
    <div><h4 class="tp-h4">What the levels mean for Express Entry</h4>{ul([
        "CLB 7 in all four skills is the minimum for the Federal Skilled Worker Program.",
        "CLB 9 is the level to aim for. It earns far more first-language points and unlocks the full skill transferability points with your degree or foreign work.",
        'See exactly what each level is worth in the <a href="/pr-points-calculator#canada">Canada CRS calculator</a>.'])}</div>
    <div><h4 class="tp-h4">What is in the test</h4>{qtypes([
        ("Speaking and Writing", "50 to 65 minutes, 7 types", ["Personal introduction", "Read Aloud", "Repeat Sentence", "Respond to a Situation", "Answer Short Question", "Summarize Written Text", "Write Email"]),
        ("Reading", "27 to 37 minutes, 5 types", ["Reading and Writing: Fill in the Blanks", "Multiple Choice, Multiple Answers", "Re-order Paragraphs", "Reading: Fill in the Blanks", "Multiple Choice, Single Answer"]),
        ("Listening", "22 to 37 minutes, 7 types", ["Summarize Spoken Text", "Multiple Choice, Multiple Answers", "Fill in the Blanks", "Multiple Choice, Single Answer", "Select Missing Word", "Highlight Incorrect Words", "Write from Dictation"]),
    ])}</div>
  </div>
  <div class="tp-tips reveal"><b>How to prepare for PTE Core</b>{ul([
    "Writing needs 88 for CLB 9, the highest bar of the four. Practise Write Email with a clear purpose, a polite tone and every point in the prompt covered.",
    "Respond to a Situation is everyday speaking: a landlord, a colleague, a shop. Keep it natural and on topic.",
    "Use Pearson's official PTE Core practice, not PTE Academic material. The tasks and topics are different.",
    "Book when your practice scores sit comfortably above your target CLB in every skill, not just on average."])}</div>
</div></section>

<section class="bx-sec tp-sec" id="tef" aria-labelledby="tef-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">{FLAG_CA} For Canada, in French</span><h2 id="tef-t" class="display">TEF Canada</h2><p>The French test IRCC accepts, run by Le français des affaires of the Paris Chamber of Commerce and Industry. For immigration you take all four sections on the same day. TCF Canada is the other accepted French test.</p></div>
  <h3 class="tp-h3">The four sections</h3>
  {tbl(["Section", "What you do", "Length"], [
      ["Compréhension écrite (reading)", "40 multiple choice questions", "60 minutes"],
      ["Compréhension orale (listening)", "40 multiple choice questions", "40 minutes"],
      ["Expression écrite (writing)", "A: continue a news article, at least 80 words (25 min). B: give and defend your opinion, at least 200 words (35 min)", "60 minutes"],
      ["Expression orale (speaking)", "A: ask questions to get information (5 min). B: argue to convince someone (10 min)", "15 minutes"]])}
  <p class="tp-note">Multiple choice answers score 1 point when right and 0 when wrong or blank, so never leave a question empty. Citizenship applicants take only listening and speaking.</p>
  <h3 class="tp-h3">TEF Canada scores and NCLC levels</h3>
  <p>For tests taken after 10 December 2023. Each section is scored from 0 to 699.</p>
  {TEF_NCLC}
  <div class="tp-two">
    <div><h4 class="tp-h4">What French is worth in Express Entry</h4>{ul([
        "NCLC 7 or higher in all four abilities adds 50 bonus CRS points if your English is CLB 5 or higher, or 25 points otherwise.",
        "French can be your first official language for the core language points, with English as your second.",
        "French-language proficiency is one of the 2026 Express Entry categories, and those rounds have had some of the lowest cut-offs.",
        "NCLC 7 is also the minimum for the Federal Skilled Worker Program if French is your first language."])}</div>
    <div><h4 class="tp-h4">One thing to get right in your profile</h4><p>IRCC tells Express Entry candidates to enter the <b>"Équivalence ancien score"</b> (previous score equivalency) shown on the TEF Canada certificate for each ability, whatever date you took the test. Entering the new 0 to 699 scores in the wrong fields is a common mistake that can lead to a refusal for incorrect language scores.</p></div>
  </div>
  <div class="tp-tips reveal"><b>How to prepare for TEF Canada</b>{ul([
    "Be honest about your level. Most people need around B2 in French to reach NCLC 7 in every section. If you are not at B1 yet, build general French first and leave test practice for the last 2 to 3 months.",
    "Listening is fast and played once. Practise with French radio and TV news daily, not only with test material.",
    "In writing section A, keep the journalistic style of the article you continue. In section B, use a clear plan: opinion, two arguments with examples, conclusion.",
    "In speaking section A, prepare about ten questions on the ad before you start. In section B, keep persuading even when the examiner disagrees.",
    "Take a full timed mock on a computer. In India the test is computer-based at Alliance Française centres, and stamina matters across nearly three hours."])}</div>
</div></section>

<section class="bx-sec tp-sec tp-alt" id="plan" aria-labelledby="plan-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Study plan</span><h2 id="plan-t" class="display">A realistic <span class="t1">week by week</span> plan</h2><p>For PTE, if you already use English at work. For TEF, if you are already around B1 in French.</p></div>
  <div class="tp-plans">
    <div class="tp-plan reveal"><b>PTE Academic or PTE Core: 4 weeks</b><ol>
      <li><b>Week 1.</b> Take a scored practice test to get a baseline. Learn every question type and its timing.</li>
      <li><b>Week 2.</b> Speaking every day: Read Aloud, Repeat Sentence and the two situation or discussion tasks. Record yourself and listen back.</li>
      <li><b>Week 3.</b> Writing and listening: essay or email, summaries, Write from Dictation. Fix spelling and grammar habits.</li>
      <li><b>Week 4.</b> Two full timed mocks. Book the test when you clear your target in every skill.</li></ol></div>
    <div class="tp-plan reveal"><b>TEF Canada: 12 weeks</b><ol>
      <li><b>Weeks 1 to 3.</b> Diagnostic mock. Learn the four sections. Daily listening to French news.</li>
      <li><b>Weeks 4 to 7.</b> Writing: one section A and one section B every week, corrected by a teacher. Build a bank of connectors and argument phrases.</li>
      <li><b>Weeks 8 to 10.</b> Speaking role plays for sections A and B, three times a week, with a partner or tutor.</li>
      <li><b>Weeks 11 and 12.</b> Full timed mocks on computer, then book the earliest session you can.</li></ol></div>
  </div>
</div></section>

<section class="bx-sec pr-videos" id="videos" aria-labelledby="vid-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Watch</span><h2 id="vid-t" class="display">Videos from the <span class="t1">test makers</span></h2><p class="lede">Pearson's own explainers for the newer PTE tasks and PTE Core, and TEF Canada material from Le français des affaires. Videos load only when you press play.</p></div>
  <div class="yt-grid pr-vgrid">{"".join(vcard(v) for v in VIDEOS)}</div>
</div></section>

<section class="bx-sec" id="sources" aria-labelledby="src-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Sources</span><h2 id="src-t" class="display">Official pages behind <span class="t2">every table</span></h2><p>Rules and fees change. Check these before you book or lodge anything.</p></div>
  <div class="pr-res-col reveal">{links(SOURCES)}</div>
</div></section>

<section class="bx-sec" id="faq" aria-labelledby="faq-t"><div class="wrap pr-faq-wrap">
  <div class="sec-head reveal"><span class="eyebrow">FAQ</span><h2 id="faq-t" class="display">Questions about <span class="t2">PTE and TEF</span></h2></div>
  {faq_html}
</div></section>

<section class="bx-sec"><div class="wrap"><div class="pt-cta reveal"><b>Know your target score? Check what it is worth.</b><p>See how many points each English or French level adds, and which visa or Express Entry stream fits you best.</p><div class="bx-ctas" style="justify-content:flex-start"><a class="btn btn-primary" href="/pr-points-calculator">PR points calculator</a><a class="btn btn-ghost" href="/pr-points-calculator#canada">Canada CRS calculator</a></div></div></div></section>
</main>
'''
    out = head + body_open + main + foot
    open(os.path.join(SITE, SLUG + ".html"), "w", encoding="utf-8").write(out)
    print("built", len(out))


if __name__ == "__main__":
    build()
