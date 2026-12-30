#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-03
Purpose: Builds site/canada.html, the Canada map page (animated province and tech-city map,
         what makes Canada unique, IT careers, pros and cons). Head, nav and footer are reused
         from site/pr-points-calculator.html so the shell stays identical to the rest of the site.
Owner: Syed Hadi (syedcreates.com)
Usage: node build/canada_geo.mjs > build/canada_geo.json && python3 build/canada_page.py
Notes: /canada is deliberately NOT linked from the nav, footer or search index. It is linked from the
       hero of /pr-points-calculator only.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
URL = "https://syedcreates.com/canada"
DATE = "2026-12-03"
DATE_H = "3 Dec 2026"
V = "20261203b"
TITLE = "Canada Map for IT Careers: Jobs, Pros and Cons"
DESC = ("Animated map of Canada with every province, territory and tech city. See what makes "
        "Canada unique, IT careers and pay, and the pros and cons in 2026.")
H1 = "Canada for IT careers: the map, the jobs, the pros and cons"
LEDE = ("Canada has 10 provinces, 3 territories and about 41.8 million people. This page maps every "
        "province and the cities where tech jobs cluster, then covers what makes Canada unique, how "
        "many IT careers exist and what they pay, and the honest pros and cons for an IT professional "
        "planning a move in 2026.")
OG_IMG = "https://syedcreates.com/img/covers/og/canada.jpg"


def esc(s):
    return html.escape(s, quote=True)


geo = json.load(open(os.path.join(ROOT, "build", "canada_geo.json"), encoding="utf-8"))
W, H = geo["width"], geo["height"]

# ---------------------------------------------------------------- data
HOURS = 1950


def per_year(h):
    return int(round(h * HOURS / 1000.0)) * 1000


# id: name, type, capital, hubs [(city key, label, CBRE rank)], wage (CA$/h, NOC 21232), hue, blurb
PROV = [
    ("BC", "British Columbia", "province", "Victoria", [("vancouver", "Vancouver", 9)], 52.40, 160,
     "Vancouver ranks 9th on CBRE's 2026 tech talent list and has the second-highest concentration of tech talent in North America, after the San Francisco Bay Area. It also posts the highest software developer median wage of any province in the Job Bank data."),
    ("AB", "Alberta", "province", "Edmonton", [("calgary", "Calgary", 15), ("edmonton", "Edmonton", 42)], 48.08, 35,
     "Calgary is the energy capital, with AI research institutions, and ranks 15th. Edmonton, the provincial capital, is known for AI and ranks 42nd. Software developers earn the same median wage as in Ontario."),
    ("SK", "Saskatchewan", "province", "Regina", [], 48.07, 95,
     "A small tech market with a software developer median wage close to Alberta and Ontario. Regina is the capital and Saskatoon is the largest city. Neither city appears in the CBRE top 50 cited on this page."),
    ("MB", "Manitoba", "province", "Winnipeg", [], 41.03, 200,
     "Winnipeg is the capital and the main job market. The software developer median wage is lower than in the larger provinces, which can be offset by a lower cost of living."),
    ("ON", "Ontario", "province", "Toronto", [("toronto", "Toronto", 3), ("waterloo", "Waterloo Region", 10), ("ottawa", "Ottawa", 14)], 48.08, 265,
     "Ontario holds about 48.8% of projected net tech employment in Canada. Toronto ranks 3rd on CBRE's list, added 75,000 tech jobs between 2022 and 2025 (the most in North America) and ranks 5th for AI employment. Waterloo Region is 10th and Ottawa, the national capital, is 14th."),
    ("QC", "Quebec", "province", "Quebec City", [("montreal", "Montreal", 11), ("quebec", "Quebec City", 37)], 45.67, 335,
     "Montreal ranks 11th, with a tech talent pool of 176,900, up 4.3% since 2022. Montreal and Quebec City (37th) are both known for gaming tech. Quebec selects its own economic immigrants under the Canada-Quebec Accord, and French is the working language of daily life."),
    ("NB", "New Brunswick", "province", "Fredericton", [], 45.67, 20,
     "Fredericton is the capital. New Brunswick is part of the Atlantic Immigration Program, which covers Nova Scotia, New Brunswick, Prince Edward Island and Newfoundland and Labrador."),
    ("NS", "Nova Scotia", "province", "Halifax", [], 40.87, 185,
     "Halifax is an emerging ocean tech centre. Nova Scotia is part of the Atlantic Immigration Program. The software developer median wage is below the national big-province level."),
    ("PE", "Prince Edward Island", "province", "Charlottetown", [], 38.46, 90,
     "Canada's smallest province by area. Charlottetown is the capital. PEI is part of the Atlantic Immigration Program, and its software developer median wage is the lowest of the ten provinces."),
    ("NL", "Newfoundland and Labrador", "province", "St. John's", [], 43.75, 50,
     "St. John's is the capital. The province is part of the Atlantic Immigration Program. Job Bank gives no outlook for some IT roles here because employment in them is low."),
    ("YT", "Yukon", "territory", "Whitehorse", [], None, 215,
     "Whitehorse is the capital. Job Bank does not publish a software developer wage for the territory. It lists a median of CA$65.68 an hour for computer and information systems managers."),
    ("NT", "Northwest Territories", "territory", "Yellowknife", [], None, 140,
     "Yellowknife is the capital. Tech employment is very small, and Job Bank does not publish a software developer wage for the territory."),
    ("NU", "Nunavut", "territory", "Iqaluit", [], None, 300,
     "Iqaluit is the capital. Job Bank does not publish a software developer wage for the territory. It lists a median of CA$75.43 an hour for computer and information systems managers."),
]

CITY_KIND = {  # city key: (label, province, kind, rank)
    "vancouver": ("Vancouver", "BC", "hub", 9), "calgary": ("Calgary", "AB", "hub", 15),
    "edmonton": ("Edmonton", "AB", "hub", 42), "toronto": ("Toronto", "ON", "hub", 3),
    "waterloo": ("Waterloo Region", "ON", "hub", 10), "ottawa": ("Ottawa", "ON", "hub", 14),
    "montreal": ("Montreal", "QC", "hub", 11), "quebec": ("Quebec City", "QC", "hub", 37),
    "victoria": ("Victoria", "BC", "cap", 0), "regina": ("Regina", "SK", "cap", 0),
    "winnipeg": ("Winnipeg", "MB", "cap", 0), "fredericton": ("Fredericton", "NB", "cap", 0),
    "halifax": ("Halifax", "NS", "cap", 0), "charlottetown": ("Charlottetown", "PE", "cap", 0),
    "stjohns": ("St. John's", "NL", "cap", 0), "whitehorse": ("Whitehorse", "YT", "cap", 0),
    "yellowknife": ("Yellowknife", "NT", "cap", 0), "iqaluit": ("Iqaluit", "NU", "cap", 0),
}
# hub label offsets: dx, dy, anchor
HUB_LBL = {"vancouver": (11, 5, "start"), "calgary": (11, 5, "start"), "edmonton": (11, 4, "start"),
           "toronto": (11, 14, "start"), "waterloo": (-11, 17, "end"), "ottawa": (-11, 2, "end"),
           "montreal": (11, 4, "start"), "quebec": (-11, 4, "end")}
# small provinces: label placed off-shore with a leader line (code, label x, label y)
LEADER = {"PE": (872, 646), "NB": (806, 744), "NS": (884, 738)}
OCEAN = [("Pacific Ocean", 30, 640, -90), ("Atlantic Ocean", 925, 790, 0), ("Arctic Ocean", 313, 137, 0),
         ("Hudson Bay", 519, 488, 0), ("United States", 341, 775, 0), ("Labrador Sea", 868, 440, 0)]

pdata = {}
for pid, name, kind, cap, hubs, wage, hue, blurb in PROV:
    pdata[pid] = {
        "name": name, "kind": kind, "capital": cap,
        "hubs": [{"name": n, "rank": r} for _, n, r in hubs],
        "wage": wage, "year": per_year(wage) if wage else None, "blurb": blurb,
    }

# ---------------------------------------------------------------- map svg


def map_svg():
    out = []
    out.append(f'<svg class="ca-svg" viewBox="0 0 {W} {H}" role="group" aria-label="Map of Canada showing 10 provinces, 3 territories and tech cities" focusable="false">')
    out.append('<defs><filter id="ca-glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter></defs>')
    out.append('<g class="ca-ocean" aria-hidden="true">')
    for t, x, y, rot in OCEAN:
        tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
        out.append(f'<text class="ca-ol" x="{x}" y="{y}" text-anchor="middle"{tr}>{esc(t)}</text>')
    out.append("</g>")
    out.append('<g class="ca-provs">')
    for i, (pid, name, kind, cap, hubs, wage, hue, blurb) in enumerate(PROV):
        d = geo["provinces"][pid]
        out.append(
            f'<g class="ca-prov" data-id="{pid}" style="--h:{hue};--i:{i}" tabindex="0" role="button" '
            f'aria-label="{esc(name)}, capital {esc(cap)}"><path d="{d}" pathLength="1"/></g>')
    out.append("</g>")
    out.append('<path id="ca-hl" class="ca-hl" d="" fill="none" aria-hidden="true"/>')
    # province code labels
    out.append('<g class="ca-codes" aria-hidden="true">')
    for pid, (x, y) in geo["labels"].items():
        if pid in LEADER:
            lx, ly = LEADER[pid]
            out.append(f'<line class="ca-lead" x1="{x}" y1="{y}" x2="{lx}" y2="{ly - 4}"/>')
            out.append(f'<text class="ca-code" x="{lx}" y="{ly + 4}" text-anchor="middle">{pid}</text>')
        else:
            out.append(f'<text class="ca-code" x="{x}" y="{y}" text-anchor="middle">{pid}</text>')
    out.append("</g>")
    out.append('<g class="ca-cities" aria-hidden="true">')
    for key, (label, prov, kind, rank) in CITY_KIND.items():
        x, y = geo["cities"][key]
        if kind == "hub":
            dx, dy, anc = HUB_LBL[key]
            out.append(
                f'<g class="ca-city ca-hub" data-prov="{prov}" transform="translate({x} {y})">'
                f'<circle class="ca-ring" r="6"/><circle class="ca-ring ca-ring2" r="6"/><circle class="ca-dot" r="5"/>'
                f'<text class="ca-cl" x="{dx}" y="{dy}" text-anchor="{anc}">{esc(label)}</text>'
                f'<title>{esc(label)}, CBRE tech talent rank {rank}</title></g>')
        else:
            out.append(
                f'<g class="ca-city ca-cap" data-prov="{prov}" transform="translate({x} {y})">'
                f'<circle class="ca-dot" r="3.6"/><title>{esc(label)}, provincial or territorial capital</title></g>')
    out.append("</g></svg>")
    return "".join(out)


def chips():
    return "".join(
        f'<button type="button" class="ca-chip" data-id="{pid}" aria-pressed="false">{pid}<span> {esc(name)}</span></button>'
        for pid, name, *_ in PROV)


def prov_table():
    rows = []
    for pid, name, kind, cap, hubs, wage, hue, blurb in PROV:
        hub = ", ".join(f"{n} (#{r})" for _, n, r in hubs) or "None in the CBRE top 50"
        w = f"CA${wage:.2f}" if wage else "Not published"
        y = f"about CA${per_year(wage):,}" if wage else "Not published"
        rows.append(f"<tr><th scope=\"row\">{esc(name)}</th><td>{kind.capitalize()}</td><td>{esc(cap)}</td>"
                    f"<td>{esc(hub)}</td><td>{w}</td><td>{y}</td></tr>")
    return "".join(rows)


# ---------------------------------------------------------------- content
UNIQUE = [
    ("Second-largest country, six time zones", "Canada covers 9,984,670 km² and spans six time zones. Its 10 provinces and 3 territories run from the Pacific to the Atlantic and north to the Arctic. The capital is Ottawa."),
    ("The longest coastline on Earth", "Canada's coastline is 243,042 km long and touches three oceans, the longest in the world. It also counts 52,455 islands, and Baffin Island alone covers 507,451 km²."),
    ("About two million lakes", "Fresh water is part of daily geography here. Canada has around two million lakes, which is why so much of the country is shaped by water, from the Great Lakes to the northern shield."),
    ("Two official languages", "English and French are both official. Quebec runs largely in French, and Express Entry keeps a French-language category, so French can lift a PR profile as well as widen the job market."),
    ("Selection by points, with Quebec on its own", "Express Entry ranks candidates by CRS points. Quebec selects its own economic immigrants under the Canada-Quebec Accord, and the Atlantic Immigration Program covers Nova Scotia, New Brunswick, PEI and Newfoundland and Labrador."),
    ("One of the lowest population densities", "About 41.8 million people share the second-largest country, so most live in a belt close to the southern border. Population grew 0.5% in the year to 1 July 2026, the slowest rate on record in the series cited."),
    ("A top-tier tech talent market", "On CBRE's 2026 ranking Toronto is 3rd, Vancouver 9th, Waterloo Region 10th and Montreal 11th. Vancouver has the second-highest concentration of tech talent in North America."),
    ("AI talent in three cities", "Toronto, Montreal and Vancouver hold about 60% of Canada's AI talent, and Toronto ranks 5th in North America for AI employment. Nearly 111,600 tech postings in 2025 required AI skills."),
]

BARS = [("Software developers", 83367), ("IT managers", 78294), ("Software engineers", 62829),
        ("User support technicians", 36932), ("Data scientists", 28762)]

CAREERS = [  # name, NOC, hourly, benefit coverage
    ("Computer and information systems managers", "20012", 66.67, "98.2%"),
    ("Software engineers and designers", "21231", 56.49, "97.1%"),
    ("Cybersecurity specialists", "21220", 49.52, "96.2%"),
    ("Software developers and programmers", "21232", 48.08, None),
    ("Information systems specialists", "21222", 48.08, None),
    ("Data scientists", "21211", 46.15, "94.2%"),
    ("Web developers and programmers", "21234", 38.46, None),
]
NO_WAGE = ["Business systems specialists (21221)", "Database analysts and data administrators (21223)",
           "Computer systems developers and programmers (21230)", "Web designers (21233)",
           "Computer network and web technicians (22220)", "User support technicians (22221)",
           "Information systems testing technicians (22222)"]

ROLES = [  # title, NOC mapping, what it does, hourly (None = none published), note on where/how
    ("Product marketing (PMM)", "NOC 10022 marketing managers", 55.29,
     "Owns positioning, messaging, launches and sales enablement for a software product, sitting between product, sales and customers. Job Bank has no separate PMM code, so I map it to marketing managers."),
    ("Channel partnerships", "NOC 41402 and 60010 (my mapping)", 45.13,
     "Recruits and grows resellers, distributors, MSPs and integrators who sell the product, and runs partner programs, margins and enablement. There is no dedicated NOC code, so the nearest groups are business development (41402) and sales management (60010)."),
    ("Alliances and technology partnerships", "NOC 41402 and 10022 (my mapping)", 45.13,
     "Builds joint go-to-market with cloud marketplaces, platform vendors and integrators, such as co-sell motions, integrations and co-marketing. Also no dedicated NOC, so I use business development as the closest wage proxy."),
    ("Go-to-market (GTM) and revenue operations", "NOC 10022 and 60010 (my mapping)", 60.10,
     "Joins pricing, segmentation, launch plans, pipeline analytics and sales process across teams. Senior GTM leads usually sit in sales or marketing management, so the sales-manager median is the closest proxy and is likely to overstate junior roles."),
    ("Tech sales (account executives, technical sales)", "NOC 62100 technical sales", 37.07,
     "Sells software, cloud and telecom products to businesses. Job Bank's median is for base wages of technical sales specialists, so commission and bonuses can lift real earnings above it. Sales managers (NOC 60010) have a higher median of CA$60.10."),
]

HUBS = [
    (3, "Toronto", "Ontario", "Added 75,000 tech jobs from 2022 to 2025, the most in North America, and ranks 5th for AI employment."),
    (9, "Vancouver", "British Columbia", "Second-highest concentration of tech talent in North America after the SF Bay Area."),
    (10, "Waterloo Region", "Ontario", "One of three Ontario markets in the top 15."),
    (11, "Montreal", "Quebec", "Tech talent pool of 176,900, up 4.3% since 2022. Known for gaming tech."),
    (14, "Ottawa", "Ontario", "The national capital. An earlier CBRE report noted more tech workers in government than in the tech industry."),
    (15, "Calgary", "Alberta", "The energy capital, with AI research institutions."),
    (37, "Quebec City", "Quebec", "Known for gaming tech."),
    (42, "Edmonton", "Alberta", "Known for AI."),
]

PROS = [
    ("PR route open for skilled workers", "IRCC's 2026 to 2028 plan holds permanent resident admissions at 380,000 a year, with 63% to 64% in the economic class. Skilled IT workers sit squarely in that stream."),
    ("A large, growing IT market", "CompTIA projects 1.54 million net tech jobs in 2026 and growth at more than twice the overall pace over five years. There were 297,702 active tech postings in 2025."),
    ("Good pay and benefits", "The Job Bank median for software engineers is CA$56.49 an hour, about CA$110,000 a year, and 97.1% have non-wage benefits such as health coverage or a pension."),
    ("Many tech hubs, not one", "Four Canadian markets sit in CBRE's global top 11: Toronto, Vancouver, Waterloo Region and Montreal. You can choose a city by lifestyle as well as by employer."),
    ("Public health care", "Provinces and territories run public health insurance. Check the waiting period in your province, because some make new arrivals wait before cover starts."),
    ("English and French", "Two official languages mean two job markets. Strong French can open Quebec and the French-language Express Entry category, where a recent cut-off was far lower than other rounds."),
    ("Space and nature", "With 9.98 million km² and about two million lakes, wilderness is close even to large cities. Many tech hubs have quick access to mountains, lakes or coast."),
]
CONS = [
    ("Housing costs", "The national average home sale price was CA$678,584 in October 2026, down 1.6% on a year earlier. Prices still vary sharply by city, so budget for rent or a deposit before you move."),
    ("A softer job market right now", "Unemployment was 6.7% in October 2026, after employment fell by 68,300 in September and by 4,700 in October. A job search can take longer than the headline tech numbers suggest."),
    ("Tighter immigration and CRS competition", "PR admissions are flat at 380,000, and new temporary resident arrivals fall from 673,650 to 385,000 in 2026. Reported November 2026 cut-offs ran from 401 to 673 depending on the round."),
    ("Points now reward Canadian experience", "From 3 November 2026 the Labour Market Integration factor adds up to 150 points for Canadian work experience or a high-wage job offer. Applicants with no Canadian experience start behind."),
    ("Hiring is concentrated", "Ontario holds about 48.8% of projected net tech employment, and Toronto, Montreal and Vancouver hold about 60% of AI talent. Outside a handful of cities, options narrow fast."),
    ("Long winters and big distances", "Six time zones and 9.98 million km² mean flights and drives are long, and winters in most regions are cold. Plan for the climate as well as the job."),
    ("Credential and assessment steps", "Foreign degrees need an Educational Credential Assessment for Express Entry, and regulated roles may need more. These steps take time and money before you can claim the points."),
]

FAQ = [
    ("How many provinces and territories does Canada have?",
     "Canada has 10 provinces and 3 territories, and its capital is Ottawa. Statistics Canada put the population at 41,798,407 on 1 July 2026, up 0.5% in a year. Non-permanent residents made up 2,779,774 of that total, or 6.7%. English and French are both official languages."),
    ("Which Canadian cities are best for IT jobs?",
     "On CBRE's Scoring Tech Talent 2026 ranking, Toronto is 3rd, Vancouver 9th, Waterloo Region 10th, Montreal 11th, Ottawa 14th and Calgary 15th. Quebec City is 37th and Edmonton 42nd. Toronto added the most tech jobs in North America from 2022 to 2025, while Vancouver has the second-highest tech talent concentration."),
    ("How many IT jobs are there in Canada?",
     "CompTIA counts 1,512,901 net tech workers in 2025 and projects about 1.54 million in 2026, or 7.1% of the national workforce. Employers posted 297,702 active tech jobs in 2025. The ICTC uses a broader definition and counts about 2.7 million digital workers as of June 2026."),
    ("How much do IT professionals earn in Canada?",
     "Job Bank medians per hour are CA$66.67 for computer and information systems managers, CA$56.49 for software engineers and CA$48.08 for software developers. Cybersecurity specialists earn CA$49.52 and data scientists CA$46.15. At 1,950 hours a year, a software developer median is about CA$94,000."),
    ("What tech business jobs exist in Canada besides engineering?",
     "Tech companies also hire for product marketing, channel partnerships, alliances, go-to-market and sales. Job Bank medians per hour are CA$55.29 for marketing managers, CA$45.13 for business development, CA$37.07 for technical sales and CA$60.10 for corporate sales managers. Hiring clusters in Toronto, Vancouver, Waterloo Region, Montreal and Ottawa."),
    ("Which province pays software developers the most?",
     "British Columbia has the highest Job Bank median for software developers at CA$52.40 an hour, about CA$102,000 a year. Alberta and Ontario follow at CA$48.08, and Saskatchewan at CA$48.07. Prince Edward Island is lowest of the ten provinces at CA$38.46. The territories do not publish a figure."),
    ("What are the main pros and cons of Canada for IT workers?",
     "The pros are an open skilled-worker PR route, a large and growing tech market, solid pay and several strong hubs. The cons are high housing costs, a softer job market in late 2026, tougher CRS competition, points favouring Canadian experience, and hiring concentrated in Ontario, Quebec and British Columbia."),
    ("Is Canada still a good move for immigrants in 2026?",
     "It can be, for the right profile. IRCC plans 380,000 permanent residents a year for 2026 to 2028, with 63% to 64% in the economic class. But temporary arrivals are being cut and the 3 November 2026 CRS change favours Canadian experience. Run your own score before you plan around it."),
]

SOURCES = [
    ("Statistics Canada, population estimates (23 Sep 2026) and Labour Force Survey (6 Nov 2026)", "https://www.statcan.gc.ca/"),
    ("Statistics Canada and Government of Canada, geography overview (area, coastline, islands, time zones)", "https://www.canada.ca/"),
    ("CompTIA, State of the Tech Workforce: Canada 2026", "https://www.comptia.org/"),
    ("CBRE, Scoring Tech Talent 2026", "https://www.cbre.com/"),
    ("Job Bank (Government of Canada), median wages by NOC 2021 occupation and province", "https://www.jobbank.gc.ca/"),
    ("Job Bank wage reports for NOC 10022, 41402, 60010 and 62100 (marketing, business development, corporate sales, technical sales)", "https://www.jobbank.gc.ca/"),
    ("IRCC, Immigration Levels Plan 2026 to 2028", "https://www.canada.ca/en/immigration-refugees-citizenship.html"),
    ("ICTC digital workforce estimate, as reported by HR Reporter (8 Oct 2026)", "https://www.hrreporter.com/"),
    ("CREA national home sales, October 2026, as reported by The Canadian Press", "https://www.crea.ca/"),
    ("Political map reference: Map of Canada, Atlas of Maps (atlasofmaps.com), CC BY 4.0", "https://atlasofmaps.com/map-of-canada/"),
]

# ---------------------------------------------------------------- shell from the PR page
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
assert person, "Person node not found"
pid_ref = person.get("@id", "https://syedcreates.com/#person")


def words(s):
    return len(s.split())


for q, a in FAQ:
    assert 40 <= words(a) <= 70, (q, words(a))
assert 40 <= words(LEDE) <= 88, words(LEDE)
assert 70 <= len(DESC) <= 160, len(DESC)

graph = [
    person,
    {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
     "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en",
     "datePublished": DATE, "dateModified": DATE, "breadcrumb": {"@id": URL + "#breadcrumb"},
     "about": {"@type": "Country", "name": "Canada"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG}},
    {"@type": "Article", "@id": URL + "#article", "headline": H1, "description": DESC,
     "author": {"@id": pid_ref}, "publisher": {"@id": pid_ref}, "datePublished": DATE, "dateModified": DATE,
     "mainEntityOfPage": {"@id": URL + "#webpage"}, "image": OG_IMG, "inLanguage": "en"},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
        {"@type": "ListItem", "position": 2, "name": "PR points calculator", "item": "https://syedcreates.com/pr-points-calculator"},
        {"@type": "ListItem", "position": 3, "name": "Canada", "item": URL}]},
    {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

head = (
    head_pre
    + "<script>document.documentElement.classList.add('js')</script>\n"
    + f"<title>{esc(TITLE)}</title>\n"
    + f'<meta name="description" content="{esc(DESC)}">\n'
    + f'<link rel="canonical" href="{URL}">\n'
    + '<meta name="robots" content="index, follow, max-image-preview:large">\n'
    + '<meta name="author" content="Syed Hadi">\n<meta name="theme-color" content="#5b3df5">\n'
    + '<meta property="og:type" content="article">\n<meta property="og:site_name" content="Syed Hadi">\n'
    + '<meta property="og:locale" content="en_IN">\n'
    + f'<meta property="og:url" content="{URL}">\n<meta property="og:title" content="{esc(TITLE)}">\n'
    + f'<meta property="og:description" content="{esc(DESC)}">\n<meta property="og:image" content="{OG_IMG}">\n'
    + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    + '<meta property="og:image:alt" content="Animated map of Canada with provinces, territories and tech cities">\n'
    + f'<meta property="article:published_time" content="{DATE}">\n<meta property="article:modified_time" content="{DATE}">\n'
    + '<meta name="twitter:card" content="summary_large_image">\n'
    + f'<meta name="twitter:title" content="{esc(TITLE)}">\n<meta name="twitter:description" content="{esc(DESC)}">\n'
    + f'<meta name="twitter:image" content="{OG_IMG}">\n'
    + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
    + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
    + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
    + '<link rel="preload" href="/assets/fonts/web/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="stylesheet" href="/assets/site.css?v=20261230a">\n'
    + f'<link rel="stylesheet" href="/assets/canada.css?v={V}">\n'
    + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
)

FLAG = ('<svg class="ca-flag" viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="30" fill="#fff"/>'
        '<rect width="15" height="30" fill="#d52b1e"/><rect x="45" width="15" height="30" fill="#d52b1e"/>'
        '<path fill="#d52b1e" d="M30 4.5l1.8 3.4 2-.9-.8 4.6 2.6-2.8.5 1.6 2.6-.5-.9 2.9 1.2.6-4.4 3.6.5 1.6-4.3-.5.1 4.4h-1.6l.1-4.4-4.3.5.5-1.6-4.4-3.6 1.2-.6-.9-2.9 2.6.5.5-1.6 2.6 2.8-.8-4.6 2 .9z"/></svg>')

hero = f"""<header class="page-hero ca-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/pr-points-calculator">PR points</a> / Canada</div>
    <div class="ca-kick"><span class="ca-chipk">Updated {DATE_H}</span><span>Map, careers, pay, pros and cons</span><span>Free to read</span></div>
    <h1 class="display">{FLAG} Canada for IT careers: <span class="tg1">the map, the jobs, the pros and cons</span></h1>
    <p>{esc(LEDE)}</p>
    <p class="ca-by">By <a href="/about">Syed Hadi</a> · <time datetime="{DATE}">Published {DATE_H}</time> · Data from Statistics Canada, CompTIA, CBRE, Job Bank and IRCC</p>
    <div class="ca-cta"><a class="btn btn-primary" href="#map">Explore the map</a><a class="btn ca-btn-ghost" href="/pr-points-calculator#canada">Check your CRS score</a></div>
  </div>
</header>
"""

map_sec = f"""<section class="bx-sec ca-sec" id="map"><div class="wrap">
  <div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">The map</span>
  <h2 class="display">Where are Canada's provinces, territories and <span class="t6">tech cities</span>?</h2>
  <p class="ca-sub">Hover, tap or use the keyboard to pick a province or territory. Filled pulsing dots are the cities on CBRE's 2026 tech talent list. Hollow dots are capitals.</p></div>
  <div class="ca-mapgrid">
    <div class="ca-mapcard">
      <div class="ca-map" id="ca-map">{map_svg()}</div>
      <div class="ca-legend" aria-hidden="true"><span><i class="ca-k-hub"></i>Tech hub (CBRE rank)</span><span><i class="ca-k-cap"></i>Capital</span></div>
      <div class="ca-ctrl"><button type="button" class="ca-play" id="ca-play" aria-pressed="false"><span class="ca-play-i" aria-hidden="true"></span><span class="ca-play-t">Play tour</span></button>
      <span class="ca-credit">Outlines are simplified. Political map reference: <a href="https://atlasofmaps.com/map-of-canada/" rel="noopener" target="_blank">Map of Canada, Atlas of Maps</a> (CC BY 4.0).</span></div>
    </div>
    <aside class="ca-panel" id="ca-panel" aria-live="polite" aria-label="Selected province or territory">
      <div class="ca-ph"><span class="ca-pk" id="ca-pk">Canada</span><h3 id="ca-pn">All of Canada</h3></div>
      <p class="ca-pb" id="ca-pbl">Pick a province or territory on the map to see its capital, tech cities, software developer pay and what stands out. Canada has 10 provinces, 3 territories, one national capital (Ottawa) and about 41.8 million people.</p>
      <dl class="ca-pd"><div><dt>Capital</dt><dd id="ca-pc">Ottawa (national)</dd></div><div><dt>Tech cities</dt><dd id="ca-ph2">Toronto, Vancouver, Waterloo Region, Montreal, Ottawa, Calgary, Quebec City, Edmonton</dd></div><div><dt>Software developer median</dt><dd id="ca-pw">CA$48.08 an hour nationally, about CA$94,000 a year</dd></div></dl>
    </aside>
  </div>
  <div class="ca-chips" id="ca-chips" role="group" aria-label="Choose a province or territory">{chips()}</div>
  <div class="ca-tw"><table class="ca-table"><caption>Provinces and territories at a glance. Wage is the Job Bank median for software developers (NOC 21232).</caption>
  <thead><tr><th scope="col">Name</th><th scope="col">Type</th><th scope="col">Capital</th><th scope="col">Tech cities (CBRE rank)</th><th scope="col">Median per hour</th><th scope="col">About per year</th></tr></thead>
  <tbody>{prov_table()}</tbody></table></div>
  <script type="application/json" id="ca-data">{json.dumps({"provinces": pdata, "national": {"wage": 48.08, "year": per_year(48.08)}}, ensure_ascii=False)}</script>
</div></section>
"""

unique_sec = ('<section class="bx-sec ca-sec ca-alt" id="unique"><div class="wrap">'
              '<div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">Uniqueness</span>'
              '<h2 class="display">What makes <span class="t6">Canada unique</span>?</h2>'
              '<p class="ca-sub">Eight things that set Canada apart, from geography to how immigration works.</p></div>'
              '<div class="ca-cards">'
              + "".join(f'<article class="ca-card reveal"><span class="ca-n">{i + 1:02d}</span><h3>{esc(t)}</h3><p>{esc(b)}</p></article>'
                        for i, (t, b) in enumerate(UNIQUE))
              + "</div></div></section>\n")

mx = max(v for _, v in BARS)
bars = "".join(
    f'<li><span class="ca-bl">{esc(n)}</span><span class="ca-bt"><i style="--w:{v / mx * 100:.1f}%"></i></span><b>+{v:,}</b></li>'
    for n, v in BARS)
role_cards = "".join(
    f'<article class="ca-role reveal"><span class="ca-rn">{esc(noc)}</span><h4>{esc(t)}</h4><p>{esc(b)}</p>'
    f'<div class="ca-rw"><b>CA${h:.2f}</b><span>an hour, about CA${per_year(h):,} a year</span></div></article>'
    for t, noc, h, b in ROLES)
career_rows = "".join(
    f'<tr><th scope="row">{esc(n)}</th><td>{noc}</td><td>CA${h:.2f}</td><td>about CA${per_year(h):,}</td><td>{b or "See Job Bank"}</td></tr>'
    for n, noc, h, b in CAREERS)
hub_rows = "".join(f"<tr><th scope=\"row\">#{r}</th><td>{esc(c)}</td><td>{esc(p)}</td><td>{esc(w)}</td></tr>" for r, c, p, w in HUBS)

careers_sec = f"""<section class="bx-sec ca-sec" id="careers"><div class="wrap">
  <div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">IT careers</span>
  <h2 class="display">How many <span class="t6">IT careers</span> are there in Canada?</h2>
  <p class="ca-sub">About 1.5 million people work in tech in Canada, across 14 core IT occupation groups.</p></div>
  <div class="ca-stats reveal">
    <div class="ca-stat"><b>1.54M</b><span>projected net tech jobs in 2026, up 1.8% (CompTIA). It was 1,512,901 in 2025, or 7.1% of the workforce.</span></div>
    <div class="ca-stat"><b>297,702</b><span>active tech job postings in 2025, of which 111,581 asked for AI skills.</span></div>
    <div class="ca-stat"><b>+307,580</b><span>net tech jobs added since 2020.</span></div>
    <div class="ca-stat"><b>14</b><span>core IT occupation groups in NOC 2021 (codes 21xxx and 22xxx). This grouping is my own.</span></div>
  </div>
  <h3 class="ca-h3">Where the growth came from, 2020 to 2025</h3>
  <ul class="ca-bars reveal" aria-label="Net job gains by occupation, 2020 to 2025">{bars}</ul>
  <p class="ca-note">Data science grew about 150% over the period. The ICTC uses a broader definition and counts roughly 2.7 million digital workers as of June 2026.</p>
  <h3 class="ca-h3">What the main IT careers pay</h3>
  <div class="ca-tw"><table class="ca-table"><caption>Job Bank national median wages, NOC 2021. Yearly figures are my estimate: hourly wage times 1,950 hours, rounded to the nearest CA$1,000.</caption>
  <thead><tr><th scope="col">Occupation</th><th scope="col">NOC</th><th scope="col">Median per hour</th><th scope="col">About per year</th><th scope="col">Non-wage benefits</th></tr></thead>
  <tbody>{career_rows}</tbody></table></div>
  <p class="ca-note">The other seven core groups have no verified wage in my notes, so see <a href="https://www.jobbank.gc.ca/" rel="noopener" target="_blank">Job Bank</a> for them: {esc("; ".join(NO_WAGE))}.</p>
  <h3 class="ca-h3">Which cities hire most</h3>
  <div class="ca-tw"><table class="ca-table"><caption>CBRE Scoring Tech Talent 2026 rank among North American markets, with what stands out.</caption>
  <thead><tr><th scope="col">Rank</th><th scope="col">City</th><th scope="col">Province</th><th scope="col">Why it stands out</th></tr></thead>
  <tbody>{hub_rows}</tbody></table></div>
  <p class="ca-note">Ontario holds about 48.8% of projected net tech employment, with Quebec and British Columbia next. Halifax is an emerging ocean tech centre but is not in the ranking cited here.</p>
  <h3 class="ca-h3" id="business-roles">Tech business roles: PMM, partnerships, alliances, GTM and sales</h3>
  <p class="ca-sub">Not every tech career is engineering. Software companies in Toronto, Vancouver, Waterloo Region, Montreal, Ottawa and Calgary also hire for these five business-side roles.</p>
  <div class="ca-roles">{role_cards}</div>
  <p class="ca-note">Job Bank medians are national hourly wages, last updated November 2025 or November 2026 depending on the group. Yearly figures are my estimate: hourly wage times 1,950 hours, rounded to the nearest CA$1,000. Job Bank does not publish dedicated codes for partnerships, alliances, PMM or GTM, so the NOC groups above are my closest mapping, not official titles. Job titles and pay in tech companies vary widely, and equity or commission is not included.</p>
  <p class="ca-note">For PR purposes, these roles sit in TEER 0 (managers), TEER 1 (business development) and TEER 2 (technical sales), which matters for Express Entry eligibility, so check the exact NOC duties against your own job offer or experience letter.</p>
</div></section>
"""


def proscons(items, cls, icon):
    return "".join(
        f'<li class="{cls}"><span class="ca-pi" aria-hidden="true">{icon}</span><div><h4>{esc(t)}</h4><p>{esc(b)}</p></div></li>'
        for t, b in items)


pc_sec = f"""<section class="bx-sec ca-sec ca-alt" id="pros-cons"><div class="wrap">
  <div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">Pros and cons</span>
  <h2 class="display">What are the <span class="t6">pros and cons</span> of Canada for IT professionals?</h2>
  <p class="ca-sub">Seven of each, with the numbers behind them.</p></div>
  <div class="ca-pc">
    <div class="ca-col ca-pro reveal"><h3><span class="ca-count">7</span> Pros</h3><ul>{proscons(PROS, "ca-li-pro", "+")}</ul></div>
    <div class="ca-col ca-con reveal"><h3><span class="ca-count">7</span> Cons</h3><ul>{proscons(CONS, "ca-li-con", "−")}</ul></div>
  </div>
  <div class="ca-read reveal"><b>My read</b><p>Canada still suits an IT professional with strong English, a few years of experience and a plan for the first 12 months. The market is large and the pay is good, but the 2026 rules reward Canadian experience and the job market is soft. Treat the move as a plan with a budget and a fallback, not a bet on one draw. This is my opinion, not immigration advice.</p></div>
</div></section>
"""

cta_sec = """<section class="bx-sec ca-sec"><div class="wrap"><div class="ca-ctabox reveal">
  <div><h2 class="display" style="font-size:clamp(24px,3vw,36px);margin:0 0 8px">Ready to see where you stand?</h2>
  <p style="margin:0;color:var(--ink-2)">Run the free Canada CRS calculator with the 3 November 2026 rules and get a report by email.</p></div>
  <a class="btn btn-primary" href="/pr-points-calculator#canada">Open the CRS calculator</a></div></div></section>
"""

faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
           '<div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
           '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
           f'<div class="sp-faq-list reveal">{faq_items}</div></div></section>\n')

src_sec = ('<section class="bx-sec ca-sec" id="sources"><div class="wrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Sources</span>'
           '<h2 class="display">Where does this <span class="t6">data</span> come from?</h2></div>'
           '<ul class="ca-src">'
           + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in SOURCES)
           + '</ul><p class="ca-note">Links go to each publisher. Search the report title there for the exact page. '
           'Job Bank wages were mostly last updated in November 2025. The province map is a simplified drawing, not a survey-accurate boundary.</p>'
           '</div></section>\n')

page = (head + '<body data-page="canada">\n' + nav + hero + '<main id="main">\n'
        + map_sec + unique_sec + careers_sec + pc_sec + cta_sec + faq_sec + src_sec + "</main>\n" + foot + "\n"
        + '<script src="/assets/common.js?v=20261103b"></script>\n'
        + '<script src="/assets/search.js?v=20261106b" defer></script>\n'
        + f'<script src="/assets/canada.js?v={V}" defer></script>\n</body>\n</html>\n')

assert "/canada" not in nav.replace(URL, "") and "/canada" not in foot, "nav or footer links to /canada"
assert "—" not in page and "–" not in page, "dash found"
open(os.path.join(SITE, "canada.html"), "w", encoding="utf-8").write(page)
print("wrote site/canada.html", len(page), "bytes; lede words", words(LEDE))
