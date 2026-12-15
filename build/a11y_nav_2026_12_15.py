#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-15
Purpose: Accessibility fix in the top navigation of every page in site/. On phones the "Schedule meeting" button shows
         only its calendar icon (the text is hidden by CSS), so screen readers announced a link with no name. This adds
         aria-label="Schedule meeting" to that button. Page builders copy the nav from existing pages, so rebuilds keep
         it. Idempotent: safe to run again.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/a11y_nav_2026_12_15.py
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BTN = re.compile(r'<a class="btn btn-primary" href="(/?schedule-meeting)">')

changed = 0
for path in sorted(glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True)):
    s = open(path, encoding="utf-8").read()
    a, b = s.find("<nav"), s.find("</nav>")
    if a < 0 or b < 0:
        continue
    nav = BTN.sub(lambda m: f'<a class="btn btn-primary" href="{m.group(1)}" aria-label="Schedule meeting">', s[a:b], count=1)
    if nav != s[a:b]:
        open(path, "w", encoding="utf-8").write(s[:a] + nav + s[b:])
        changed += 1
print("pages changed:", changed)
