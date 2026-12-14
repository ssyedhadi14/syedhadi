#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-14
Purpose: Builds site/canada-calculator.html, a monthly living cost calculator for a family of two adults and one
         child in Toronto, Montreal and Vancouver, side by side. Every default figure lives in DATA below with its
         source; the same numbers feed the page copy, the FAQ and the calculator (site/assets/canada-calculator.js),
         so they never disagree. Head, nav and footer come from site/pr-points-calculator.html.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/canada_calculator_page.py && python3 build/llms_build.py && python3 build/audit_seo_geo.py
       Update DATA and DATE when new rent reports or fares come out, then rerun.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SLUG = "canada-calculator"
URL = "https://syedcreates.com/" + SLUG
DATE = "2026-12-14"
DATE_H = "14 Dec 2026"
V = "20261214a"
TITLE = "Canada Living Cost Calculator: Toronto, Montreal, Vancouver"
DESC = ("What a family of two adults and one child spends a month in Toronto, Montreal and Vancouver in 2026, "
        "and what part-time and odd jobs pay in each city.")
OG_IMG = f"https://syedcreates.com/img/covers/og/{SLUG}.jpg"
CITIES = ["toronto", "montreal", "vancouver"]
NAMES = {"toronto": "Toronto", "montreal": "Montreal", "vancouver": "Vancouver"}


def esc(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------------ data (CAD a month unless noted)
# Rent: Statistics Canada Quarterly Rent Statistics, average asking rent, second quarter 2026 (new tenants).
# Transit: Toronto = TTC fare cap, 47 paid trips x $3.30 (from 1 Sep 2026); Montreal = STM All Modes A monthly
#   from 1 Jul 2026; Vancouver = TransLink 1-zone adult monthly from 1 Jul 2026. Children 11 and under ride free
#   in Montreal, 12 and under in Toronto and Vancouver. Teen fares: TTC youth cap 47 x $2.35, STM reduced monthly,
#   TransLink concession monthly.
# Childcare under 6: Ontario CWELCC average about $19 a day; Quebec subsidized rate $9.95 a day from 1 Jan 2027;
#   B.C. average about $19 a day after fee reductions. 21.75 care days a month.
# Car insurance: Ontario average $2,550 a year (Rates.ca 2026), Quebec about $900, B.C. about $1,832 (IBC).
# Food: Canada's Food Price Report 2026, family of four $17,572 a year, scaled to two adults and one child.
DATA = {
    "rent": {"1": {"toronto": 2090, "montreal": 1480, "vancouver": 2280},
             "2": {"toronto": 2650, "montreal": 1820, "vancouver": 3030}},
    "power": {"toronto": 110, "montreal": 80, "vancouver": 90},
    "internet": {"toronto": 75, "montreal": 75, "vancouver": 75},
    "phones": {"toronto": 80, "montreal": 80, "vancouver": 80},
    "tenant": {"toronto": 30, "montreal": 30, "vancouver": 30},
    "groceries": 1000,
    "daycare_day": {"toronto": 19.00, "montreal": 9.95, "vancouver": 19.00},
    "care_days": 21.75,
    "adult_pass": {"toronto": 155.10, "montreal": 110.00, "vancouver": 117.20},
    "teen_pass": {"toronto": 110.45, "montreal": 66.00, "vancouver": 66.95},
    "car_ins": {"toronto": 213, "montreal": 75, "vancouver": 153},
    "car_run": 350,
    "eating_out": 250,
    "household": 300,
    "kid_extras": 150,
    "lifestyle": {"lean": {"groceries": 0.85, "eating_out": 0.4, "household": 0.7, "kid_extras": 0.6},
                  "typical": {"groceries": 1, "eating_out": 1, "household": 1, "kid_extras": 1},
                  "comfort": {"groceries": 1.25, "eating_out": 2, "household": 1.5, "kid_extras": 1.7}},
    "ccb": {"under6": 8157, "six17": 6883, "t1": 38237, "t2": 82847, "r1": 0.07, "r2": 0.032},
    # Part-time and odd jobs, $ an hour: Job Bank median for the Toronto, Montreal and Lower Mainland-Southwest
    # regions (wage data published Nov 2025), raised to the minimum wage in force in Dec 2026 where the median is
    # below it (ON $17.95 from 1 Oct 2026, QC $16.60 from 1 May 2026, BC $18.25 from 1 Jun 2026).
    # Babysitting uses the provincial median for Quebec and B.C. App delivery uses the legal minimum per hour of
    # engaged time: Ontario $17.95 (DPWRA), B.C. $21.89; Quebec has no app minimum, so the general minimum is shown.
    "minwage": {"toronto": 17.95, "montreal": 16.60, "vancouver": 18.25},
    "jobs": {
        "cashier": {"name": "Cashier or retail", "pay": {"toronto": 17.95, "montreal": 16.60, "vancouver": 18.25}},
        "barista": {"name": "Barista or food counter", "pay": {"toronto": 17.95, "montreal": 17.50, "vancouver": 18.25}},
        "cleaner": {"name": "Cleaner", "pay": {"toronto": 19.23, "montreal": 20.00, "vancouver": 21.91}},
        "warehouse": {"name": "Warehouse helper", "pay": {"toronto": 21.00, "montreal": 21.00, "vancouver": 20.00}},
        "security": {"name": "Security guard", "pay": {"toronto": 19.00, "montreal": 20.00, "vancouver": 23.00}},
        "babysit": {"name": "Babysitter or nanny", "pay": {"toronto": 20.85, "montreal": 21.00, "vancouver": 19.00}},
        "tutor": {"name": "Tutor", "pay": {"toronto": 18.00, "montreal": 21.98, "vancouver": 18.25}},
        "delivery": {"name": "Food delivery app", "pay": {"toronto": 17.95, "montreal": 16.60, "vancouver": 21.89}},
    },
    "weeks_per_month": 52 / 12,
}


def defaults(city, beds="2", age="u6", move="transit", style="typical", care=True):
    d, L = DATA, DATA["lifestyle"][style]
    rows = {
        "rent": d["rent"][beds][city],
        "power": d["power"][city], "internet": d["internet"][city], "phones": d["phones"][city], "tenant": d["tenant"][city],
        "groceries": round(d["groceries"] * L["groceries"]),
        "childcare": round(d["daycare_day"][city] * d["care_days"]) if (care and age == "u6") else 0,
        "transit": round((2 if move == "transit" else 1) * d["adult_pass"][city] + (d["teen_pass"][city] if age == "teen" else 0), 2),
        "car": (d["car_ins"][city] + d["car_run"]) if move == "car" else 0,
        "eating_out": round(d["eating_out"] * L["eating_out"]),
        "household": round(d["household"] * L["household"]),
        "kid_extras": round(d["kid_extras"] * L["kid_extras"]),
    }
    return rows


TOT = {c: round(sum(defaults(c).values())) for c in CITIES}
T1 = {c: round(sum(defaults(c, beds="1").values())) for c in CITIES}
CHEAP = min(TOT, key=TOT.get)
DEAR = max(TOT, key=TOT.get)
GAP = TOT[DEAR] - TOT[CHEAP]
CCB_MAX = round(DATA["ccb"]["under6"] / 12)
money = lambda n: f"${n:,.0f}"
assert TOT == {"toronto": 5368, "montreal": 4221, "vancouver": 5652}, TOT

H1 = "Canada cost of living calculator for a family of three"
LEDE = (f"A family of two adults and one young child spends about {money(TOT['vancouver'])} a month in Vancouver, "
        f"{money(TOT['toronto'])} in Toronto and {money(TOT['montreal'])} in Montreal in 2026, with a two-bedroom rental, "
        f"licensed daycare and transit passes. Montreal costs about {money(GAP)} a month less than Vancouver. "
        f"Change any number below to see your own budget.")

ROWS = [  # key, label, hint
    ("rent", "Rent", "Average asking rent for new tenants"),
    ("power", "Electricity and heat", "Apartment, estimate"),
    ("internet", "Home internet", "Unlimited plan"),
    ("phones", "Two phone plans", "About $40 a line"),
    ("tenant", "Tenant insurance", "Often required by landlords"),
    ("groceries", "Groceries", "Two adults and one child"),
    ("childcare", "Childcare", "Licensed daycare, child under 6"),
    ("transit", "Transit", "Monthly passes or fare cap"),
    ("car", "Car", "Insurance, fuel, upkeep, parking"),
    ("eating_out", "Eating out and fun", "Restaurants, outings"),
    ("household", "Clothes and household", "Clothing, toiletries, home"),
    ("kid_extras", "Child extras", "Activities, supplies, clothes"),
]

FAQ = [
    ("How much does a family of three need to live in Toronto?",
     f"Plan on about {money(TOT['toronto'])} a month, or {money(TOT['toronto'] * 12)} a year after tax, for two adults and a "
     "child under six. That covers a two-bedroom rental at about $2,650, daycare at the Ontario average of about $19 a day, "
     "two transit fare caps and a typical food budget. A one-bedroom brings it down by about $560."),
    ("Is Montreal cheaper than Toronto and Vancouver for a family?",
     f"Yes. Montreal comes to about {money(TOT['montreal'])} a month against {money(TOT['toronto'])} in Toronto and "
     f"{money(TOT['vancouver'])} in Vancouver. Rent is $800 to $1,200 lower, subsidized daycare costs $9.95 a day from "
     "January 2027, and electricity and car insurance are the cheapest of the three. Wages are often lower too."),
    ("How much is daycare in Toronto, Montreal and Vancouver?",
     "In a licensed space, Ontario parents pay about $19 a day on average, capped at $22. Quebec subsidized daycare is $9.65 a "
     "day in 2026 and $9.95 from January 2027. B.C. averages about $19 a day after fee reductions, and $10 a day sites cost "
     "$200 a month. Waitlists are long everywhere, so apply early."),
    ("Does the Canada Child Benefit cover part of these costs?",
     f"It can cover a lot. From July 2026 to June 2027 the benefit pays up to {money(CCB_MAX)} a month for a child under six, "
     "tax free. It shrinks as family income rises: by 7% of income above $38,237 for one child, then more slowly above $82,847. "
     "Enter your family net income above to see your estimate."),
    ("How much do part-time jobs pay in Toronto, Montreal and Vancouver?",
     "Most entry jobs pay at or near minimum wage: $17.95 an hour in Toronto, $16.60 in Montreal and $18.25 in Vancouver. "
     "Cleaning, warehouse, security and babysitting pay more, about $19 to $23 an hour. Twenty hours a week at $20 earns about "
     "$1,730 a month before tax, which covers a third or more of a family's costs."),
    ("How many hours can international students work in Canada?",
     "Students with a valid study permit who are enrolled full time can work up to 24 hours a week off campus during "
     "academic terms, and full time during scheduled breaks such as summer and winter holidays. Hours on campus have no weekly cap. "
     "Turn on the student switch above to flag any plan that goes over 24 hours."),
    ("Can newcomers get $9.95 a day daycare in Quebec?",
     "Not always. The reduced rate needs a parent who is a Canadian citizen, a permanent resident, a refugee or a person with a "
     "Quebec selection certificate allowed to apply for permanent residence. Many work permit holders pay a non-subsidized "
     "daycare's own rate, often $40 to $60 a day, then get part back through a Quebec refundable tax credit."),
]

SOURCES = [
    ("Statistics Canada, Quarterly rent statistics", "https://www150.statcan.gc.ca/n1/daily-quotidien/260609/dq260609c-eng.htm"),
    ("Rentals.ca and Urbanation, National Rent Report, December 2026", "https://rentals.ca/national-rent-report"),
    ("Canada's Food Price Report 2026, Dalhousie University", "https://www.dal.ca/sites/agri-food/research/canada-s-food-price-report-2026.html"),
    ("Ontario, child care fees under CWELCC", "https://www.ontario.ca/page/quality-child-care-more-families"),
    ("Quebec, educational childcare rates", "https://www.quebec.ca/en/family-and-support-for-individuals/childhood/childcare-centres/costs"),
    ("B.C., Child Care Fee Reduction Initiative", "https://www2.gov.bc.ca/gov/content/family-social-supports/caring-for-young-children/childcarebc-programs/child-care-fee-reduction-initiative-provider-opt-in-status/information-for-families"),
    ("TTC monthly fare capping", "https://www.ttc.ca/farecapping"),
    ("STM fares, Montreal", "https://www.stm.info/en/info/fares"),
    ("TransLink pricing and fare zones", "https://www.translink.ca/transit-fares/pricing-and-fare-zones"),
    ("CRA, Canada Child Benefit: how much you can get", "https://www.canada.ca/en/revenue-agency/services/child-family-benefits/canada-child-benefit/how-much.html"),
    ("Rates.ca, average car insurance in Ontario", "https://rates.ca/insurance-quotes/auto/ontario"),
    ("Job Bank, wages by occupation and region", "https://www.jobbank.gc.ca/wagereport/occupation/14309"),
    ("Ontario, rights and protections for digital platform workers", "https://www.ontario.ca/page/rights-and-protections-digital-platform-workers"),
    ("B.C., minimum wage for delivery and ride-hail workers", "https://www2.gov.bc.ca/gov/content/employment-business/employment-standards-advice/employment-standards/forms-resources/igm/esr-part-4-section-18-2"),
    ("B.C., minimum wage", "https://www2.gov.bc.ca/gov/content/employment-business/employment-standards-advice/employment-standards/wages/minimum-wage"),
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
     "mainEntity": {"@id": URL + "#app"},
     "about": [{"@type": "City", "name": NAMES[c]} for c in CITIES]},
    {"@type": "WebApplication", "@id": URL + "#app", "name": "Canada cost of living calculator", "url": URL,
     "applicationCategory": "FinanceApplication", "operatingSystem": "Any, in a web browser", "isAccessibleForFree": True,
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"}, "description": DESC, "author": {"@id": pid},
     "featureList": ["Toronto, Montreal and Vancouver side by side", "Rent, food, daycare, transit, car and utilities",
                     "Canada Child Benefit estimate", "Part-time and odd job pay by city", "Earnings against living costs",
                     "Every figure editable", "Saved in your browser"]},
    {"@type": "Table", "@id": URL + "#table", "about": "Typical monthly costs for two adults and one child under six, 2026"},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
        {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://syedcreates.com/calculator"},
        {"@type": "ListItem", "position": 3, "name": "Canada cost of living calculator", "item": URL}]},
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
    + '<meta property="og:image:alt" content="Canada cost of living calculator for Toronto, Montreal and Vancouver">\n'
    + f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(TITLE)}">\n'
    + f'<meta name="twitter:description" content="{esc(DESC)}">\n<meta name="twitter:image" content="{OG_IMG}">\n'
    + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
    + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
    + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
    + '<link rel="preload" href="/assets/fonts/web/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
    + '<link rel="stylesheet" href="/assets/site.css?v=20261207c">\n'
    + f'<link rel="stylesheet" href="/assets/canada-calculator.css?v={V}">\n'
    + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
)

hero = f"""<header class="page-hero cc-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/calculator">Calculators</a> / Canada cost of living</div>
    <h1 class="display">{esc(H1)}: <span class="tg1">Toronto, Montreal and Vancouver</span></h1>
    <p>{esc(LEDE)}</p>
    <p class="cc-by">Built by <a href="/about">Syed Hadi</a> · <time datetime="{DATE}">Updated {DATE_H}</time> · Figures from Statistics Canada, transit agencies and provincial governments</p>
    <div class="cc-stats">""" + "".join(
    f'<div class="cc-stat"><span>{NAMES[c]}</span><b>{money(TOT[c])}</b><small>a month</small></div>' for c in ["vancouver", "toronto", "montreal"]
) + """</div>
    <div class="cc-jump"><a class="btn btn-primary" href="#calculator">Living costs</a><a class="btn cc-ghost" href="#jobs">Part-time job pay</a></div>
  </div>
</header>
"""

opt = lambda name, val, label, on=False: f'<label class="cc-pill"><input type="radio" name="{name}" value="{val}"{" checked" if on else ""}><span>{label}</span></label>'
controls = f"""<section class="cc-app-sec" id="calculator" aria-label="Cost of living calculator"><div class="wrap">
  <div class="cc-controls">
    <fieldset><legend>Home</legend><div class="cc-pills">{opt("beds", "1", "1 bedroom")}{opt("beds", "2", "2 bedrooms", True)}</div></fieldset>
    <fieldset><legend>Your child</legend><div class="cc-pills">{opt("age", "u6", "Under 6", True)}{opt("age", "kid", "6 to 12")}{opt("age", "teen", "13 to 17")}</div></fieldset>
    <fieldset><legend>Daycare</legend><div class="cc-pills">{opt("care", "1", "Licensed daycare", True)}{opt("care", "0", "Not needed")}</div></fieldset>
    <fieldset><legend>Getting around</legend><div class="cc-pills">{opt("move", "transit", "Transit only", True)}{opt("move", "car", "One car and one pass")}</div></fieldset>
    <fieldset><legend>Spending style</legend><div class="cc-pills">{opt("style", "lean", "Lean")}{opt("style", "typical", "Typical", True)}{opt("style", "comfort", "Comfortable")}</div></fieldset>
    <fieldset class="cc-inc"><legend><label for="cc-income">Family net income a year</label></legend>
      <div class="cc-money"><span>$</span><input id="cc-income" type="number" inputmode="numeric" min="0" step="1000" placeholder="e.g. 90000"></div>
      <small>Optional. Used only to estimate your Canada Child Benefit.</small></fieldset>
  </div>

  <div class="cc-cards" id="cc-cards">""" + "".join(
    f'<div class="cc-card" data-city="{c}"><span class="cc-city">{NAMES[c]}</span><b class="cc-total">{money(TOT[c])}</b>'
    f'<small class="cc-sub">a month</small><div class="cc-bar"><i></i></div><small class="cc-year"></small><small class="cc-net"></small></div>'
    for c in CITIES) + """</div>

  <div class="cc-tablewrap"><table class="cc-table" id="cc-table">
    <caption>Monthly costs in Canadian dollars. Tap any amount to change it.</caption>
    <thead><tr><th scope="col">Cost</th>""" + "".join(f'<th scope="col">{NAMES[c]}</th>' for c in CITIES) + """</tr></thead>
    <tbody>""" + "".join(
    f'<tr data-row="{k}"><th scope="row"><b>{esc(lab)}</b><small>{esc(hint)}</small></th>' + "".join(
        f'<td><span class="cc-cell"><span>$</span><input type="number" inputmode="decimal" min="0" step="1" data-city="{c}" data-key="{k}" '
        f'value="{round(defaults(c)[k])}" aria-label="{esc(lab)}, {NAMES[c]}"></span></td>' for c in CITIES) + "</tr>"
    for k, lab, hint in ROWS) + """</tbody>
    <tfoot>
      <tr class="cc-sum"><th scope="row">Total a month</th>""" + "".join(f'<td data-sum="{c}">{money(TOT[c])}</td>' for c in CITIES) + """</tr>
      <tr class="cc-ccb"><th scope="row">Canada Child Benefit<small>Estimate, tax free</small></th>""" + "".join(f'<td data-ccb="{c}">Add income</td>' for c in CITIES) + """</tr>
      <tr class="cc-after"><th scope="row">After the benefit</th>""" + "".join(f'<td data-after="{c}">-</td>' for c in CITIES) + """</tr>
      <tr class="cc-rule"><th scope="row">Income for rent at 30%<small>Gross household income a year</small></th>""" + "".join(f'<td data-rule="{c}"></td>' for c in CITIES) + """</tr>
    </tfoot>
  </table></div>
  <div class="cc-tools"><button type="button" class="btn cc-ghost" id="cc-reset">Reset to averages</button><button type="button" class="btn cc-ghost" id="cc-copy">Copy summary</button><span class="cc-saved" id="cc-saved" aria-live="polite">Your changes are saved in this browser.</span></div>
</div></section>
"""

J = DATA["jobs"]
job_opts = "".join(f'<option value="{k}">{esc(v["name"])}</option>' for k, v in J.items())
pay_rows = "".join(
    f'<tr><th scope="row">{esc(v["name"])}</th>' + "".join(f'<td>${v["pay"][c]:.2f}</td>' for c in CITIES) + "</tr>" for k, v in J.items())
EX = {c: round(20 * DATA["jobs"]["cleaner"]["pay"][c] * DATA["weeks_per_month"]) for c in CITIES}
jobs_sec = f"""<section class="bx-sec cc-sec cc-jobs" id="jobs"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Part-time and odd jobs</span>
  <h2 class="display">How much can a <span class="t6">part-time job</span> pay in each city?</h2>
  <p class="cc-sub">Pick one or more jobs and the hours you can work. You will see the monthly pay in each city and how much of the family budget above it covers. Twenty hours a week as a cleaner pays about {money(EX['vancouver'])} a month in Vancouver, {money(EX['montreal'])} in Montreal and {money(EX['toronto'])} in Toronto before tax.</p></div>
  <div class="cc-jobapp" id="cc-jobapp">
    <div class="cc-jobs-list" id="cc-jobs-list"></div>
    <template id="cc-job-tpl"><div class="cc-job"><label class="cc-jl"><span>Job</span><select class="cc-jsel">{job_opts}</select></label>
      <label class="cc-jl cc-jh"><span>Hours a week</span><input class="cc-jhrs" type="number" inputmode="numeric" min="1" max="60" step="1"></label>
      <button type="button" class="cc-jdel" aria-label="Remove this job">&times;</button></div></template>
    <div class="cc-jobtools">
      <button type="button" class="btn cc-ghost" id="cc-jadd">Add another job</button>
      <label class="cc-jl cc-jded"><span>Tax and payroll deductions</span><span class="cc-money"><input id="cc-jded" type="number" inputmode="numeric" min="0" max="50" step="1"><span>%</span></span></label>
      <label class="cc-switch"><input type="checkbox" id="cc-jstudent"><span>I'm an international student</span></label>
    </div>
    <p class="cc-jwarn" id="cc-jwarn" hidden></p>
    <div class="cc-cards cc-jcards">""" + "".join(
    f'<div class="cc-card" data-jcity="{c}"><span class="cc-city">{NAMES[c]}</span><b class="cc-jtotal">$0</b><small class="cc-sub">a month before tax</small>'
    f'<div class="cc-bar"><i></i></div><small class="cc-jnet"></small><small class="cc-jcover"></small></div>' for c in CITIES) + """</div>
  </div>
  <h3 class="cc-h3">Typical hourly pay, December 2026</h3>
  <div class="cc-tablewrap"><table class="cc-table cc-paytable"><caption>Median pay an hour from Job Bank, or the current minimum wage where that is higher.</caption>
    <thead><tr><th scope="col">Job</th>""" + "".join(f'<th scope="col">{NAMES[c]}</th>' for c in CITIES) + f"""</tr></thead>
    <tbody>{pay_rows}<tr class="cc-min"><th scope="row">Minimum wage</th>""" + "".join(f'<td>${DATA["minwage"][c]:.2f}</td>' for c in CITIES) + """</tr></tbody></table></div>
  <p class="cc-note">Delivery apps pay their minimum only for engaged time, from accepting an order to dropping it off, so pay per logged-in hour is often lower. Tips come on top. Quebec sets no minimum for app work. Odd jobs found through apps or neighbours, like moving help or yard work, often pay $20 to $30 an hour in cash but come with no guarantee; pick any job above and type your own rate in the table.</p>
</div></section>
"""

notes = f"""<section class="bx-sec cc-sec cc-alt" id="breakdown"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">What drives the gap</span>
  <h2 class="display">Why does <span class="t6">Montreal</span> cost less?</h2></div>
  <div class="cc-why">
    <div><h3>Rent is the biggest line</h3><p>A two-bedroom asks about $1,820 in Montreal, $2,650 in Toronto and $3,030 in Vancouver. Rent alone explains most of the difference. Long-time tenants pay far less than these new-lease prices.</p></div>
    <div><h3>Daycare is cheapest in Quebec</h3><p>Subsidized daycare is $9.95 a day from January 2027, about $216 a month. Ontario and B.C. average about $19 a day, about $413 a month, though B.C. $10 a day sites cost $200.</p></div>
    <div><h3>Transit is similar, cars are not</h3><p>Two adults pay $220 to $310 a month for transit and young children ride free in all three. A car adds most in Toronto, where insurance averages about $213 a month.</p></div>
    <div><h3>Food costs the same everywhere</h3><p>Groceries for two adults and a young child run about $1,000 a month, based on Canada's Food Price Report 2026. Shopping at discount chains can cut that by a fifth.</p></div>
  </div>
  <p class="cc-note">Moving to Canada for work? Check your Express Entry score with the <a href="/pr-points-calculator">PR points calculator</a>, compare provinces for tech jobs in <a href="/canada">Canada IT jobs</a>, and prepare for the language test with the free <a href="/ielts">IELTS</a> and <a href="/tef">TEF Canada</a> guides.</p>
</div></section>
"""

faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
           '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
           f'<div class="sp-faq-list">{faq_items}</div></div></section>\n')

src_sec = ('<section class="bx-sec cc-sec" id="sources"><div class="wrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Sources and method</span>'
           '<h2 class="display">Where do these <span class="t6">numbers</span> come from?</h2></div>'
           '<p class="cc-sub">Rents are average asking rents for new tenants from Statistics Canada for the second quarter of 2026. '
           'Transit uses fares in force in December 2026. Daycare uses provincial averages for a licensed full-time space. '
           'Food scales the Food Price Report family of four to two adults and a young child. Electricity, phones, internet and '
           'the spending lines are estimates for an apartment. Prices include sales tax. Income tax, savings and debt are not included, '
           'and neither are provincial child benefits, so treat this as a starting point.</p>'
           '<ul class="cc-src">' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in SOURCES)
           + '</ul></div></section>\n')

data_js = '<script>window.CC_DATA=' + json.dumps(DATA, separators=(",", ":")) + ';</script>\n'
page = (head + f'<body data-page="{SLUG}">\n' + nav + hero + '<main id="main">\n' + controls + jobs_sec + notes + faq_sec + src_sec
        + "</main>\n" + foot + "\n" + data_js
        + '<script src="/assets/common.js?v=20261103b"></script>\n<script src="/assets/search.js?v=20261106b" defer></script>\n'
        + f'<script src="/assets/canada-calculator.js?v={V}" defer></script>\n</body>\n</html>\n')
assert "—" not in page and "–" not in page, "dash found"
open(os.path.join(SITE, SLUG + ".html"), "w", encoding="utf-8").write(page)
print(f"wrote site/{SLUG}.html {len(page)} bytes | totals {TOT} | 1 bed {T1} | lede words {words(LEDE)}")
