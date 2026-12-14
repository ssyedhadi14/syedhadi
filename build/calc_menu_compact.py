#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-03
Purpose: Replaces the large image-card Calculator mega menu with a compact 3-column list
         (small icon cards, one line each) on every built page, and bumps the site.css cache key.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/calc_menu_compact.py   (idempotent; run after any full rebuild of site/*.html)
"""
import glob
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
NEWV = "20261207c"

IC = {
    "coins": '<circle cx="9" cy="9" r="5"/><path d="M14.5 9.5A5 5 0 1 1 9.5 15"/>',
    "home": '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "car": '<path d="M4 16V11l2-5h12l2 5v5M4 16h16M4 16v2h3v-2M17 16v2h3v-2"/><circle cx="8" cy="13" r="1"/><circle cx="16" cy="13" r="1"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.600-7 10-7 10z"/>',
    "flame": '<path d="M12 3c1 4 5 5.500 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 1-9z"/>',
    "chart": '<path d="M4 20V4M4 20h16M8 16l4-5 3 3 5-7"/>',
    "brief": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/>',
    "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    "bldg": '<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M10 21v-4h4v4"/>',
    "gauge": '<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-5"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.500-4.500"/>',
    "spark": '<path d="M12 3l1.800 5.200L19 10l-5.200 1.800L12 17l-1.800-5.200L5 10l5.200-1.800z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.500 8.500l-2 5-5 2 2-5z"/>',
    "star": '<path d="M12 3l2.700 5.600 6.100.9-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.9z"/>',
}


def item(key, href, title, desc, icon, hue, new=False):
    n = '<em class="cm-new">NEW</em>' if new else ""
    return (f'<a class="cm-i" data-p="{key}" href="{href}"><span class="cm-ic" style="--h:{hue}"><svg viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[icon]}</svg></span>'
            f'<span class="cm-t"><b>{title}{n}</b><small>{desc}</small></span></a>')


COLS = [
    ("Money and loans", [
        ("salarycalc", "/salary-calculator", "Salary Growth", "Your corpus in 45 years", "chart", 150, True),
        ("loan", "/loan-calculator", "Loan EMI Planner", "Close it in half the time", "home", 215, True),
        ("fire", "/fire-calculator", "FIRE Calculator", "Your number and age", "flame", 20, False),
        ("mf", "/mutual-fund-returns-calculator", "Mutual Fund Returns", "50 funds, SIP and lumpsum", "coins", 45, False),
        ("car", "/car-mileage-calculator", "Car Mileage and Cost", "Fuel cost per km", "car", 195, False),
    ]),
    ("Career and life", [
        ("pr_calc", "/pr-points-calculator", "PR Points", "Australia and Canada CRS", "flag", 355, True),
        ("canada_calc", "/canada-calculator", "Canada Living Costs", "Toronto, Montreal, Vancouver", "home", 330, True),
        ("salary", "/pmm-salary-2026#calculator", "PMM Salary", "India product marketing pay", "brief", 265, False),
        ("careers", "/software-careers-for-students", "Software Career Quiz", "Find the role that fits you", "compass", 175, False),
        ("bmi", "/bmi-calculator", "BMI and Habits", "Indian cut offs, tracker", "heart", 5, True),
        ("khums", "/qums", "Qums Calculator", "Khums in three steps", "star", 290, False),
    ]),
    ("GTM tools and scorecards", [
        ("tool_company", "/company-research", "Company Research", "ARR, customers, pain points", "bldg", 255, True),
        ("tool_seo", "/seo-aeo-score", "SEO and AEO Score", "Score any URL out of 100", "search", 160, False),
        ("tool_ai", "/ai-visibility-checker", "AI Visibility Checker", "Are AI answers citing you?", "spark", 285, False),
        ("tool_gtm", "/gtm-health-check", "GTM Health Check", "Spot the gaps in your GTM", "gauge", 25, False),
        ("tool_partner", "/partner-readiness-score", "Partner Readiness", "Is your program ready?", "link", 200, False),
    ]),
]


def menu_html():
    cols = "".join(
        f'<div class="cm-col"><span class="cm-h">{h}</span>' + "".join(item(*i) for i in items) + "</div>"
        for h, items in COLS)
    return (f'<div class="dd-menu mm mm-calc mm-compact"><div class="cm-grid">{cols}</div>'
            '<div class="mm-all"><a href="/calculator">View all calculators and tools &rarr;</a></div></div>')


def patch(t):
    s = t.find('<div class="dd-menu mm mm-calc')
    if s < 0:
        return t, False
    depth, j = 0, s
    for m in re.finditer(r"<div\b|</div>", t[s:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            j = s + m.end()
            break
    return t[:s] + menu_html() + t[j:], True


n = 0
for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
    if "/brand-assets/" in f or "/downloads/" in f:
        continue
    t = open(f, encoding="utf-8").read()
    new, ok = patch(t)
    new2 = re.sub(r"site\.css\?v=\d+[a-z]?", f"site.css?v={NEWV}", new)
    if ok or new2 != t:
        open(f, "w", encoding="utf-8").write(new2)
        n += ok
print("pages patched:", n)
