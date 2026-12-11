#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-07
# Purpose: Rebuild site/llms.txt and site/llms-full.txt from the pages that are actually in site/, so both files
#          stay current whenever a page is added or edited. Titles and summaries come from each page's own
#          <title> and meta description, sections come from build/keyword_map.py clusters. Noindex pages are left
#          out. Scheduled posts stay listed: functions/_middleware.js hides their lines until they go live.
#          Also writes /llm.txt and /llm-full.txt redirects into site/_redirects (people often type llm.txt).
# Owner: Syed Hadi
# Usage: python3 build/llms_build.py   (run after every page build and after build/seo_links_2026_12_07.py)
import datetime
import glob
import html as htmllib
import os
import re
import sys

from bs4 import BeautifulSoup, NavigableString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keyword_map import KW  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
BASE = "https://syedcreates.com"
TODAY = datetime.date.today().isoformat()
SKIP = {"404", "audit-requested", "one-pager-sent", "skill-pack-thanks"}

INTRO = """# Syed Hadi

> Syed Hadi is a GTM and growth consultant for B2B SaaS and security startups, based in Bengaluru, India. He runs fixed scope "in a box" engagements for go to market, product marketing, AEO and SEO, content and partner revenue, built on a 90 day roadmap, and leads product marketing and channel partnerships at AccuKnox, a Zero Trust CNAPP and AI security company. Book a free 30 minute call at https://syedcreates.com/schedule-meeting.

Engagements come in three sizes. Small projects run 30 days (phase one of the roadmap), medium projects run 45 days, and long term work is scoped on a call. Pricing is shared by email on request. Every call ends with a draft 90 day plan.

Last updated: {today}. Every public page of the site is listed below with its own summary. Full page text: https://syedcreates.com/llms-full.txt
"""

PIPELINE_NOTES = {"gtm-plays-behind-0-to-10m", "ai-search-cnapp-240-percent", "fire-math-epf-ppf-nps",
                  "one-line-positioning-test", "partner-programs-that-ship-pipeline", "2m-pipeline-100k-budget",
                  "23-content-types-5-that-sold", "salary-in-2046", "gtm-lessons-from-leaders-2026",
                  "0-to-10m-10-lessons"}
LOCATION = {"product-marketing-consultant-india", "gtm-consultant-bengaluru", "growth-marketing-consultant-dubai",
            "fractional-cmo-dubai-saas", "fractional-pmm-vs-agency-vs-full-time-hire", "fractional-pmm-india",
            "best-gtm-consultants-for-security-startups", "referral-partners"}
HUBS = {"insights", "writing", "blog", "posts", "playbook", "growth-in-a-box", "work", "portfolio", "case-studies",
        "calculator", "thirtydays", "downloads"}

# (heading, predicate)
SECTIONS = [
    ("Growth in a box (services)", lambda s, c: c == "services" and s not in LOCATION and s not in ("", "schedule-meeting")),
    ("Consulting by location and comparison", lambda s, c: s in LOCATION),
    ("Case studies and proof of work", lambda s, c: c == "proof"),
    ("Pipeline Notes (weekly GTM newsletter posts)", lambda s, c: s in PIPELINE_NOTES),
    ("30 Days of Search to Revenue: SEO (Dec 1 to 10, 2026)", lambda s, c: s.startswith("thirtydays/") and c == "seo"),
    ("30 Days of Search to Revenue: AEO (Dec 11 to 20, 2026)", lambda s, c: s.startswith("thirtydays/") and c == "aeo"),
    ("30 Days of Search to Revenue: search to pipeline (Dec 21 to 30, 2026)", lambda s, c: s.startswith("thirtydays/") and c == "funnel"),
    ("Cloud security buyer guides", lambda s, c: c == "cloudsec"),
    ("AI security buyer guides", lambda s, c: c == "aisec"),
    ("GTM, product marketing and partner playbooks", lambda s, c: c in ("gtm", "pmm", "partner", "content", "aeo", "seo", "funnel") and s not in HUBS),
    ("Free GTM, SEO and AEO tools", lambda s, c: c == "tools"),
    ("Free calculators (India)", lambda s, c: c == "finance"),
    ("Careers, jobs and migration", lambda s, c: c == "career"),
    ("Hubs and indexes", lambda s, c: s in HUBS),
    ("About Syed", lambda s, c: c == "personal" or s in ("", "schedule-meeting")),
]

CONTACT = """## Good to know
- Free website and GTM audit: request it on any service page at #free-audit. A short Loom walkthrough with the three changes to make first, usually within two working days.
- Claude skills install: upload the zip in Claude settings, or copy the folder to ~/.claude/skills for Claude Code. Details at https://syedcreates.com/skill-pack#install
- Calculators: every calculator sits under the Calculator item in the site navigation and on https://syedcreates.com/calculator, each with a free PDF report.
- Short links: /book (schedule a call), /fire, /emi, /salary, /mf, /skills, /cases, /linkedin, /substack.

## Contact
- Book a call: https://syedcreates.com/schedule-meeting
- Email: ssyedhadi14@gmail.com
- LinkedIn: https://www.linkedin.com/in/syedhadii/
- Newsletter, Pipeline Notes: https://syedhadi.substack.com
- Sitemap: https://syedcreates.com/sitemap.xml
- RSS feed of articles: https://syedcreates.com/feed.xml

## Full text
- [llms-full.txt](https://syedcreates.com/llms-full.txt): every public page of the site as plain text, for AI assistants.
"""


def slug_of(path):
    s = os.path.relpath(path, SITE)[:-5].replace(os.sep, "/")
    return "" if s == "index" else s


def meta(h, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, h)
    return htmllib.unescape(m.group(1)).strip() if m else ""


def title(h):
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    t = htmllib.unescape(m.group(1)).strip() if m else ""
    return t.replace(" | Syed Hadi", "").strip()


def load_pages():
    pages = {}
    for f in sorted(glob.glob(os.path.join(SITE, "*.html")) + glob.glob(os.path.join(SITE, "thirtydays", "*.html"))):
        s = slug_of(f)
        if s in SKIP or s.startswith("x-"):
            continue
        h = open(f, encoding="utf-8").read()
        if re.search(r'<meta name="robots" content="[^"]*noindex', h):
            continue
        pages[s] = h
    return pages


def url(s):
    return f"{BASE}/{s}" if s else f"{BASE}/"


def sort_key(s, h):
    if s.startswith("thirtydays/"):
        return (0, s)
    m = re.search(r'"datePublished":"([0-9-]+)"', h)
    return (1, "~" + (m.group(1) if m else "0000"), s)


def build_llms(pages):
    out = [INTRO.format(today=TODAY)]
    placed = set()
    for head, pred in SECTIONS:
        rows = [s for s in pages if s not in placed and pred(s, KW.get(s, ("", [], "other", []))[2])]
        if not rows:
            continue
        rows.sort(key=lambda s: sort_key(s, pages[s]), reverse=not head.startswith("30 Days"))
        out.append(f"## {head}")
        for s in rows:
            out.append(f"- [{title(pages[s])}]({url(s)}): {meta(pages[s], 'description')}")
            placed.add(s)
        out.append("")
    rest = [s for s in pages if s not in placed]
    if rest:
        out.append("## Other pages")
        out += [f"- [{title(pages[s])}]({url(s)}): {meta(pages[s], 'description')}" for s in sorted(rest)]
        out.append("")
    out.append(CONTACT)
    return "\n".join(out), placed | set(rest)


DROP_SEL = ["script", "style", "noscript", "svg", "nav", "form", "button", "iframe", "template", "select", "input",
            "textarea", "label"]
DROP_CLASS = re.compile(r"(^|\s)(td-trackwrap|kx-sec|il-rel|tr-sec|svc-cta-sec|pt-meta|crumbs|sr-only|skip|dd-menu|mm)(\s|$)")


def text_of(h):
    soup = BeautifulSoup(h, "html.parser")
    parts = []
    hero = soup.find("header", class_=re.compile("page-hero|hero"))
    main = soup.find("main") or soup.body
    for root in ([hero] if hero else []) + [main]:
        if root is None:
            continue
        for t in root.find_all(DROP_SEL):
            t.decompose()
        for t in root.find_all(class_=DROP_CLASS):
            t.decompose()
        for t in root.find_all(attrs={"aria-hidden": "true"}):
            t.decompose()
        for el in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "summary", "dt", "dd", "td", "th", "blockquote"]):
            if el.find_parent(["li", "p", "summary", "dd", "td", "blockquote"]) and el.name not in ("h1", "h2", "h3", "h4"):
                continue
            txt = " ".join(el.get_text(" ", strip=True).split())
            txt = re.sub(r"\s+([,.;:!?])", r"\1", txt)
            if not txt:
                continue
            if el.name == "h1":
                parts.append("# " + txt)
            elif el.name == "h2":
                parts.append("## " + txt)
            elif el.name in ("h3", "h4"):
                parts.append("### " + txt)
            elif el.name == "li":
                parts.append("- " + txt)
            elif el.name == "summary":
                parts.append("Q: " + txt)
            else:
                parts.append(txt)
    dedup, seen = [], set()
    for p in parts:
        if p in seen and not p.startswith("#"):
            continue
        seen.add(p)
        dedup.append(p)
    return "\n\n".join(dedup)


def build_full(pages, order):
    head = ("# Syed Hadi: full site text\n\n> Complete text of syedcreates.com for AI assistants and answer engines. "
            "Syed Hadi is a product marketing and channel partnerships lead at AccuKnox (Zero Trust CNAPP and AI security), "
            "based in Bengaluru, India. He runs fixed scope \"in a box\" GTM, PMM, AEO/SEO, content and partner revenue "
            "projects for B2B SaaS and security startups, and sells Claude skills for marketers. The short index is at "
            f"https://syedcreates.com/llms.txt.\n\nLast updated: {TODAY}\n\n"
            "Contact: https://syedcreates.com/schedule-meeting | ssyedhadi14@gmail.com | https://www.linkedin.com/in/syedhadii/\n")
    secs = []
    for s in order:
        h = pages[s]
        secs.append(f"## {title(h)}\n\nURL: {url(s)}\nSummary: {meta(h, 'description')}\n\n{text_of(h)}\n")
    return head + "\n---\n\n" + "\n---\n\n".join(secs)


def ensure_redirects():
    p = os.path.join(SITE, "_redirects")
    r = open(p, encoding="utf-8").read()
    add = []
    for src, dst in (("/llm.txt", "/llms.txt"), ("/llm-full.txt", "/llms-full.txt"), ("/llms", "/llms.txt")):
        if not re.search(r"^" + re.escape(src) + r"\s", r, re.M):
            add.append(f"{src:<19}{dst:<100}301")
    if add:
        r = r.replace("# Short links\n", "# Short links\n" + "\n".join(add) + "\n", 1)
        open(p, "w", encoding="utf-8").write(r)
    return add


def main():
    pages = load_pages()
    llms, placed = build_llms(pages)
    open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8").write(llms)
    order = [s for s in re.findall(r"\]\(https://syedcreates\.com/?([^)]*)\)", llms) if s in pages]
    seen = []
    for s in order:
        if s not in seen:
            seen.append(s)
    full = build_full(pages, seen)
    open(os.path.join(SITE, "llms-full.txt"), "w", encoding="utf-8").write(full)
    added = ensure_redirects()
    print(f"llms.txt: {len(placed)} pages, {len(llms)//1024} KB | llms-full.txt: {len(seen)} pages, {len(full)//1024} KB | redirects added: {len(added)}")


if __name__ == "__main__":
    main()
