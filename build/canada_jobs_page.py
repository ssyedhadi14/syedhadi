#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-15
Purpose: Builds site/canada-jobs.html, a Canada job search hub for two target profiles:
           1. product marketing and partnerships in B2B SaaS and cybersecurity
           2. bilingual French-English roles: data and insights analysis, French teaching, translation
         For each profile: target titles with NOC codes, the job boards that fit, and one-click searches that
         open each board filtered by title and city (Toronto, Montreal, Vancouver, anywhere in Canada, remote).
         Plus an application tracker board (Saved, Applied, Interviewing, Offer, Closed) saved in the browser.
         No personal names or employers appear on the page. Head, nav and footer come from
         site/pr-points-calculator.html.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/canada_jobs_page.py && python3 build/seo_links_2026_12_07.py --today <date> && python3 build/llms_build.py
"""
import html
import json
import os
import re
from urllib.parse import quote_plus

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SLUG = "canada-jobs"
URL = "https://syedcreates.com/" + SLUG
DATE = "2026-12-15"
DATE_H = "15 Dec 2026"
V = "20261215a"
TITLE = "Canada Job Boards: Product Marketing and Bilingual French"
DESC = ("Canadian job boards for product marketing roles and bilingual French-English jobs, with one-click "
        "searches by city and an application tracker.")
OG_IMG = f"https://syedcreates.com/img/covers/og/{SLUG}.jpg"


def esc(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------------ places
# li = LinkedIn location text, ix = Indeed and Job Bank location text
PLACES = [
    {"k": "toronto", "name": "Toronto", "li": "Toronto, Ontario, Canada", "ix": "Toronto, ON"},
    {"k": "montreal", "name": "Montreal", "li": "Montreal, Quebec, Canada", "ix": "Montréal, QC"},
    {"k": "vancouver", "name": "Vancouver", "li": "Vancouver, British Columbia, Canada", "ix": "Vancouver, BC"},
    {"k": "canada", "name": "Anywhere in Canada", "li": "Canada", "ix": ""},
    {"k": "remote", "name": "Remote", "li": "Canada", "ix": "Remote", "remote": True},
]

# ------------------------------------------------------------------ boards
# url: search template with {q} and {loc}; open: landing page when the board has no reliable search URL.
BOARDS = {
    "linkedin": {"name": "LinkedIn Jobs", "url": "https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}{remote}",
                 "why": "The biggest pool for marketing and tech roles. Turn on job alerts for each title."},
    "indeed": {"name": "Indeed Canada", "url": "https://ca.indeed.com/jobs?q={q}&l={loc}",
               "why": "Widest coverage of small and mid-size employers, in English and French."},
    "jobbank": {"name": "Job Bank", "url": "https://www.jobbank.gc.ca/jobsearch/jobsearch?searchstring={q}&locationstring={loc}",
                "why": "Government of Canada board. Postings show the NOC code, wage and whether the employer hires newcomers."},
    "workintech": {"name": "Work In Tech (Communitech)", "url": "https://www1.communitech.ca/jobs?q={q}",
                   "why": "Free national board for Canadian startups and scale-ups, pulled straight from company career pages."},
    "pma": {"name": "Product Marketing Alliance jobs", "open": "https://jobs.productmarketingalliance.com/",
            "why": "A job board only for product marketing roles, from associate to VP, including remote roles open to Canada."},
    "wellfound": {"name": "Wellfound", "open": "https://wellfound.com/jobs",
                  "why": "Startup roles with salary and equity shown up front. Filter by Toronto, Montreal, Vancouver or remote."},
    "gcjobs": {"name": "GC Jobs (federal public service)", "open": "https://www.canada.ca/en/services/jobs/opportunities/government.html",
               "why": "Federal jobs, many of them bilingual. Being fluent in French is a real advantage here."},
    "quebecemploi": {"name": "Québec emploi", "open": "https://www.quebec.ca/en/employment/find-job-internship/view-job-offers",
                     "why": "The Quebec government's free job site for every employer in the province."},
    "jobillico": {"name": "Jobillico", "open": "https://www.jobillico.com/fr",
                  "why": "A Quebec job board, strong for Montreal employers and French-language roles."},
    "jobboom": {"name": "Jobboom", "open": "https://www.jobboom.com/fr",
                "why": "Another long-running Quebec board, useful for bilingual office and analyst roles."},
    "ate": {"name": "Apply to Education", "open": "https://www.applytoeducation.com/",
            "why": "Most Ontario school boards, including Toronto's, post their French teaching jobs here."},
    "maf": {"name": "Make a Future, teach in French in BC", "open": "https://enseigner.makeafuture.ca/",
            "why": "BC school districts post French immersion and Core French jobs here, including on-call work."},
}

# ------------------------------------------------------------------ profiles
PROFILES = [
    {
        "k": "pmm", "short": "Product marketing", "tag": "B2B SaaS and cybersecurity",
        "name": "Product marketing and partnerships in B2B SaaS and cybersecurity",
        "who": ("Six or more years across product marketing, partner programs and technical project work, with a computer "
                "science degree and an MBA in business analytics. The strongest fit is a product marketing or partner "
                "marketing role at a security, cloud or developer-tools company that sells to technical buyers."),
        "titles": [
            ("Product Marketing Manager", "Product Marketing Manager", "11202"),
            ("Senior Product Marketing Manager", "Senior Product Marketing Manager", "11202"),
            ("Technical Product Marketing Manager", "Technical Product Marketing Manager", "11202"),
            ("Partner Marketing Manager", "Partner Marketing Manager", "11202"),
            ("Partnerships or Channel Manager", "Partnerships Manager", "10022"),
            ("Go-to-Market Manager", "Go-to-Market Manager", "10022"),
            ("Cybersecurity Product Marketing", "Cybersecurity Product Marketing", "11202"),
            ("Solutions Marketing Manager", "Solutions Marketing Manager", "11202"),
        ],
        "boards": ["linkedin", "workintech", "pma", "indeed", "wellfound", "jobbank"],
        "tips": [
            "Lead the resume with numbers: pipeline influenced, partner revenue, win rate, launches shipped.",
            "Security companies cluster in Toronto, Waterloo, Ottawa and Montreal. Remote roles from US companies often hire in Canada too.",
            "The Canadian Cybersecurity Network also runs a job board just for security companies, worth a weekly check.",
            "Ask for a referral before applying where you can. In Canadian tech, referred candidates are far more likely to get an interview.",
        ],
    },
    {
        "k": "fr", "short": "Bilingual French", "tag": "Data, teaching, translation",
        "name": "Bilingual French-English: data analysis, French teaching and translation",
        "who": ("A master's degree in French, a study exchange in France, working German, and current experience as a "
                "bilingual data analyst, plus years of teaching French to adults. Three paths fit: bilingual analyst "
                "and market research roles, French instruction, and translation or localization."),
        "titles": [
            ("Bilingual Data Analyst", "Bilingual Data Analyst", "21223"),
            ("Market Research Analyst, bilingual", "Bilingual Market Research Analyst", "41403"),
            ("Insights or Reporting Analyst, French", "French Data Analyst", "21223"),
            ("Analyste de données bilingue", "Analyste de données bilingue", "21223"),
            ("French Instructor or Language Trainer", "French Instructor", "41220"),
            ("French Teacher, Core French or Immersion", "French Teacher", "41221"),
            ("French Tutor", "French Tutor", "43100"),
            ("Translator or Localization Specialist, French", "French Translator", "51114"),
            ("Bilingual Customer Success Specialist", "Bilingual Customer Success", "64409"),
        ],
        "boards": ["linkedin", "indeed", "jobbank", "gcjobs", "quebecemploi", "jobillico", "jobboom", "ate", "maf"],
        "tips": [
            "Keep a French résumé (CV) ready as well as the English one. Montreal employers often read the French one first.",
            "Teaching in public schools needs a provincial licence: Ontario College of Teachers in Ontario, the Teacher Regulation Branch in BC. Some Ontario boards hire uncertified French teachers for occasional work while that is in progress.",
            "Private language schools, tutoring companies and corporate language trainers do not need a teaching licence, and they hire all year.",
            "Federal bilingual jobs test your second language during hiring. A TEF Canada or DELF score on your résumé shows your French level up front.",
        ],
    },
]


def search_url(board, q, place):
    b = BOARDS[board]
    if "url" not in b:
        return b["open"]
    loc = place["li"] if board == "linkedin" else ("" if board == "jobbank" and place.get("remote") else place["ix"])
    return b["url"].format(q=quote_plus(q), loc=quote_plus(loc), remote="&f_WT=2" if place.get("remote") else "")


FAQ = [
    ("Which job boards work best for product marketing jobs in Canada?",
     "LinkedIn has the most product marketing openings, so set alerts for each title and city. Add Work In Tech for "
     "Canadian startups and scale-ups, the Product Marketing Alliance board for PMM-only roles, and Wellfound for startups "
     "that show salary up front. Indeed and Job Bank catch the rest, including employers that hire newcomers."),
    ("Where can bilingual French and English speakers find jobs in Canada?",
     "Start with GC Jobs for federal roles, many of them bilingual, and Québec emploi, Jobillico and Jobboom for Montreal "
     "employers. LinkedIn and Indeed work well with French titles such as analyste de données bilingue. For teaching, "
     "Ontario school boards post on Apply to Education and BC districts on Make a Future."),
    ("Can permanent residents and newcomers apply for federal government jobs?",
     "Yes. Anyone living in Canada can apply to most jobs open to the public. When candidates are equally qualified, the "
     "federal public service must hire veterans first, then Canadian citizens and permanent residents, ahead of others. "
     "Bilingual jobs also include a second language test during hiring."),
    ("Do I need a licence to teach French in Canada?",
     "To teach in a public school, yes: the Ontario College of Teachers in Ontario and the Teacher Regulation Branch in "
     "BC. Some Ontario boards hire uncertified French teachers for occasional work. Language schools, tutoring companies "
     "and corporate trainers do not need a licence, so they are the quickest way to start teaching."),
]

SOURCES = [
    ("Communitech, Work In Tech job board", "https://communitech.ca/start-and-grow/yourself-and-your-teams/list-your-company/"),
    ("Product Marketing Alliance, product marketing job board", "https://www.productmarketingalliance.com/about"),
    ("Public Service Commission, applying for Government of Canada jobs", "https://www.canada.ca/en/public-service-commission/jobs/services/gc-jobs/applying-government-canada-jobs-what-expect.html"),
    ("Public Service Commission, language requirements for candidates", "https://www.canada.ca/en/public-service-commission/jobs/services/gc-jobs/language-requirements-candidates.html"),
    ("Québec, view job offers in Québec emploi", "https://www.quebec.ca/en/employment/find-job-internship/view-job-offers"),
    ("B.C., teach in French", "https://www2.gov.bc.ca/gov/content/education-training/k-12/teach/become-a-teacher/teach-in-french"),
    ("Make a Future, job application path to teach in French in BC", "https://enseigner.makeafuture.ca/teach-in-french-in-bc/job-application-process/"),
    ("Durham District School Board, careers in French as a Second Language", "https://www.ddsb.ca/en/about-ddsb/careers-french-as-a-second-language.aspx"),
]

# ------------------------------------------------------------------ shell
pr = open(os.path.join(SITE, "pr-points-calculator.html"), encoding="utf-8").read()
head_pre = pr[: pr.find("<title>")]
nav = pr[pr.find("<nav>"): pr.find('<header class="page-hero pr-hero">')]
foot = pr[pr.find("<footer"): pr.find("</footer>") + len("</footer>")]
about = open(os.path.join(SITE, "about.html"), encoding="utf-8").read()
person = None
for blk in re.findall(r'<script type="application/ld\+json"[^>]*>([\s\S]*?)</script>', about):
    for n in json.loads(blk).get("@graph", []):
        if n.get("@type") == "Person":
            person = n
assert person
pid = person.get("@id", "https://syedcreates.com/#person")

H1 = "Canada job boards for product marketing and bilingual French roles"
LEDE = ("Not every job board suits every career. This page lists the boards that actually carry product marketing and "
        "partnership roles in B2B SaaS and cybersecurity, and the ones built for bilingual French-English work in data, "
        "teaching and translation. Pick a role and a city, open each search in one click, and track every application "
        "on the board below.")


def words(s):
    return len(s.split())


for q, a in FAQ:
    assert 40 <= words(a) <= 70, (q, words(a))
assert 40 <= words(LEDE) <= 88, words(LEDE)
assert 70 <= len(DESC) <= 160, len(DESC)
assert 30 <= len(TITLE) <= 60, len(TITLE)

graph = [
    person,
    {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
     "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en", "datePublished": DATE, "dateModified": DATE,
     "breadcrumb": {"@id": URL + "#breadcrumb"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG},
     "mainEntity": {"@id": URL + "#boards"}, "about": [{"@type": "Country", "name": "Canada"}]},
    {"@type": "ItemList", "@id": URL + "#boards", "name": "Canadian job boards by target profile",
     "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": b["name"], "url": b.get("open") or b["url"].split("?")[0]}
                         for i, b in enumerate(BOARDS.values())]},
    {"@type": "WebApplication", "@id": URL + "#tracker", "name": "Job application tracker", "url": URL + "#tracker",
     "applicationCategory": "BusinessApplication", "operatingSystem": "Any, in a web browser", "isAccessibleForFree": True,
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"}, "author": {"@id": pid},
     "description": "Track job applications from saved to offer, kept in your browser, with CSV export."},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
        {"@type": "ListItem", "position": 2, "name": "Canada IT jobs", "item": "https://syedcreates.com/canada"},
        {"@type": "ListItem", "position": 3, "name": "Canada job boards", "item": URL}]},
    {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

head = (
    head_pre
    + "<script>document.documentElement.classList.add('js')</script>\n"
    + f"<title>{esc(TITLE)}</title>\n<meta name=\"description\" content=\"{esc(DESC)}\">\n"
    + f'<link rel="canonical" href="{URL}">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
    + '<meta name="author" content="Syed Hadi">\n<meta name="theme-color" content="#5b3df5">\n'
    + '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Syed Hadi">\n<meta property="og:locale" content="en_IN">\n'
    + f'<meta property="og:url" content="{URL}">\n<meta property="og:title" content="{esc(TITLE)}">\n'
    + f'<meta property="og:description" content="{esc(DESC)}">\n<meta property="og:image" content="{OG_IMG}">\n'
    + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    + '<meta property="og:image:alt" content="Canada job boards for product marketing and bilingual French roles">\n'
    + f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(TITLE)}">\n'
    + f'<meta name="twitter:description" content="{esc(DESC)}">\n<meta name="twitter:image" content="{OG_IMG}">\n'
    + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
    + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
    + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
    + '<link rel="preload" href="/assets/fonts/web/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
    + '<link rel="stylesheet" href="/assets/site.css?v=20261230a">\n'
    + f'<link rel="stylesheet" href="/assets/canada-jobs.css?v={V}">\n'
    + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
)

hero = f"""<header class="page-hero cj-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/canada">Canada IT jobs</a> / Canada job boards</div>
    <h1 class="display">{esc(H1)}: <span class="tg1">search, apply, track</span></h1>
    <p>{esc(LEDE)}</p>
    <p class="cj-by"><time datetime="{DATE}">Updated {DATE_H}</time> · Boards checked against official and board sources</p>
    <div class="cj-jump"><a class="btn btn-primary" href="#search">Search the boards</a><a class="btn cj-ghost" href="#tracker">Open the tracker</a></div>
  </div>
</header>
"""

default_place = PLACES[0]
tabs = "".join(f'<button type="button" class="cj-tab" role="tab" id="tab-{p["k"]}" aria-controls="panel-{p["k"]}" aria-selected="{"true" if i == 0 else "false"}" data-p="{p["k"]}"><b>{esc(p["short"])}</b><small>{esc(p["tag"])}</small></button>' for i, p in enumerate(PROFILES))
places = "".join(f'<label class="cj-pill"><input type="radio" name="cj-place" value="{pl["k"]}"{" checked" if i == 0 else ""}><span>{esc(pl["name"])}</span></label>' for i, pl in enumerate(PLACES))
panels = ""
for i, p in enumerate(PROFILES):
    t0 = p["titles"][0]
    titles = "".join(f'<label class="cj-pill"><input type="radio" name="cj-title-{p["k"]}" value="{j}"{" checked" if j == 0 else ""}><span>{esc(t[0])}</span></label>' for j, t in enumerate(p["titles"]))
    cards = "".join(
        f'<article class="cj-board" data-b="{b}"><div><h4>{esc(BOARDS[b]["name"])}</h4><p>{esc(BOARDS[b]["why"])}</p></div>'
        f'<a class="btn {"btn-primary" if "url" in BOARDS[b] else "cj-ghost"} cj-go" href="{esc(search_url(b, t0[1], default_place))}" target="_blank" rel="noopener">'
        f'{"Search" if "url" in BOARDS[b] else "Open board"} <span aria-hidden="true">&#8599;</span></a></article>' for b in p["boards"])
    noc = "".join(f'<li><b>{esc(t[0])}</b><span>NOC {t[2]}</span></li>' for t in p["titles"])
    tips = "".join(f"<li>{esc(x)}</li>" for x in p["tips"])
    panels += f"""<div class="cj-panel" role="tabpanel" id="panel-{p["k"]}" aria-labelledby="tab-{p["k"]}" data-p="{p["k"]}"{"" if i == 0 else " hidden"}>
    <h2 class="cj-h2">{esc(p["name"])}</h2>
    <p class="cj-who">{esc(p["who"])}</p>
    <fieldset class="cj-field"><legend>Role to search</legend><div class="cj-pills">{titles}</div></fieldset>
    <div class="cj-boards">{cards}</div>
    <div class="cj-two">
      <div class="cj-box"><h3>Titles and NOC codes</h3><ul class="cj-noc">{noc}</ul><small>NOC codes are the ones Express Entry and Job Bank use for these roles. Check the duties on each posting before you rely on one.</small></div>
      <div class="cj-box"><h3>What helps on these boards</h3><ul class="cj-tips">{tips}</ul></div>
    </div>
  </div>
"""

search_sec = f"""<section class="cj-sec" id="search" aria-label="Job board search"><div class="wrap">
  <div class="cj-tabs" role="tablist" aria-label="Target profile">{tabs}</div>
  <fieldset class="cj-field cj-where"><legend>Where</legend><div class="cj-pills">{places}</div></fieldset>
  {panels}
</div></section>
"""

cols = [("saved", "Saved"), ("applied", "Applied"), ("interview", "Interviewing"), ("offer", "Offer"), ("closed", "Closed")]
board_opts = "".join(f'<option value="{esc(b["name"])}">{esc(b["name"])}</option>' for b in BOARDS.values()) + '<option value="Company website">Company website</option><option value="Referral">Referral</option><option value="Other">Other</option>'
tracker_sec = f"""<section class="cj-sec cj-alt" id="tracker"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Application tracker</span>
  <h2 class="display">Where is every <span class="t6">application</span>?</h2>
  <p class="cj-sub">Add each job when you save or apply, then move it along as it progresses. Everything stays in this browser. Export to a spreadsheet any time.</p></div>
  <form class="cj-add" id="cj-add" autocomplete="off">
    <label><span>Role</span><input name="role" required maxlength="120" placeholder="Product Marketing Manager"></label>
    <label><span>Company</span><input name="company" required maxlength="120" placeholder="Company name"></label>
    <label><span>Found on</span><select name="board">{board_opts}</select></label>
    <label><span>Profile</span><select name="profile">""" + "".join(f'<option value="{p["k"]}">{esc(p["short"])}</option>' for p in PROFILES) + """</select></label>
    <label class="cj-wide"><span>Posting link</span><input name="link" type="url" maxlength="500" placeholder="https://"></label>
    <button class="btn btn-primary" type="submit">Add to board</button>
  </form>
  <div class="cj-stats" id="cj-stats"></div>
  <div class="cj-kanban" id="cj-kanban">""" + "".join(
    f'<div class="cj-col" data-col="{k}"><h3>{n} <span class="cj-n">0</span></h3><div class="cj-cards"></div></div>' for k, n in cols) + """</div>
  <div class="cj-tools"><button type="button" class="btn cj-ghost" id="cj-csv">Export CSV</button><button type="button" class="btn cj-ghost" id="cj-filter" aria-pressed="false">Show one profile</button><button type="button" class="btn cj-ghost cj-warn" id="cj-clear">Clear board</button></div>
</div></section>
"""

next_sec = """<section class="cj-sec" id="next"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Before you apply</span>
  <h2 class="display">What else should be <span class="t6">ready</span>?</h2></div>
  <div class="cj-why">
    <div><h3>Language scores</h3><p>Employers and immigration both read them. Prepare with the free <a href="/ielts">IELTS</a>, <a href="/tef">TEF Canada</a> and <a href="/pte-tef-preparation-guide">PTE and TEF guide</a>.</p></div>
    <div><h3>Your PR points</h3><p>A job offer is not needed for Express Entry, but your score decides your timeline. Check it with the <a href="/pr-points-calculator">PR points calculator</a>.</p></div>
    <div><h3>The monthly budget</h3><p>Compare rent, daycare and transit in each city, and what part-time work pays, with the <a href="/canada-calculator">Canada cost of living calculator</a>.</p></div>
    <div><h3>Interviews</h3><p>Practise product marketing and partnership questions with <a href="/interview-prep">interview prep</a>, and see where tech jobs cluster on the <a href="/canada">Canada IT jobs map</a>.</p></div>
  </div>
</div></section>
"""

faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
           '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
           f'<div class="sp-faq-list">{faq_items}</div></div></section>\n')
src_sec = ('<section class="cj-sec cj-alt" id="sources"><div class="wrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Sources</span>'
           '<h2 class="display">Where does this <span class="t6">come from</span>?</h2></div>'
           '<p class="cj-sub">Boards were checked in December 2026. Search links open each site with your role and city filled in; '
           'boards without a stable search link open on their home page. This page is not affiliated with any board.</p>'
           '<ul class="cj-src">' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in SOURCES)
           + '</ul></div></section>\n')

data = {"places": PLACES, "boards": BOARDS, "profiles": [{"k": p["k"], "short": p["short"], "titles": [[t[0], t[1]] for t in p["titles"]], "boards": p["boards"]} for p in PROFILES]}
page = (head + f'<body data-page="{SLUG}">\n' + nav + hero + '<main id="main">\n' + search_sec + tracker_sec + next_sec + faq_sec + src_sec
        + "</main>\n" + foot + "\n" + '<script>window.CJ_DATA=' + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ';</script>\n'
        + '<script src="/assets/common.js?v=20261103b"></script>\n<script src="/assets/search.js?v=20261106b" defer></script>\n'
        + f'<script src="/assets/canada-jobs.js?v={V}" defer></script>\n</body>\n</html>\n')
assert "—" not in page and "–" not in page, "dash found"
body_only = hero + search_sec + tracker_sec + next_sec + faq_sec + src_sec
for bad in ["Afsah", "afsah", "Zehra", "Syed", "Hadi", "Numerator", "AccuKnox", "Inlingua", "Fluent Fast"]:
    assert bad not in body_only, bad
    assert bad not in json.dumps(data), bad
for bad in ["Afsah", "afsah", "Zehra", "Numerator", "Inlingua", "Fluent Fast"]:
    assert bad not in page, bad
open(os.path.join(SITE, SLUG + ".html"), "w", encoding="utf-8").write(page)
print(f"wrote site/{SLUG}.html {len(page)} bytes | lede words {words(LEDE)}")
