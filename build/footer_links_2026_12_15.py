#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-15
Purpose: Footer update on every page in site/. Adds Rajab, Sha'ban and Ramadan to the footer Links column (after Brand,
         before Privacy) and an llms.txt link next to Sitemap in the bottom strip. Page builders copy the footer from
         existing pages, so running this once keeps the change in future rebuilds. Idempotent: safe to run again.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/footer_links_2026_12_15.py
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SAC = '<a href="/rajab">Rajab</a><a href="/shaban">Sha\'ban</a><a href="/ramadhan">Ramadan</a>'
SM_STYLE = 'margin-left:14px;color:inherit;text-decoration:underline;text-underline-offset:3px'

# Links column: Brand then Privacy, in double or single quotes (the 404 page uses single quotes)
BRAND_PRIV = re.compile(r"""(<a href=(["'])/brand\2>Brand</a>)(<a href=(["'])/privacy\4>Privacy</a>)""")
SITEMAP = re.compile(r'(<a href="/sitemap" style="[^"]*">Sitemap</a>)')

changed = 0
for path in sorted(glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True)):
    s = open(path, encoding="utf-8").read()
    o = s
    foot = s.rfind('<footer')
    if foot < 0:
        continue
    head, f = s[:foot], s[foot:]
    if 'href="/shaban"' not in f and "href='/shaban'" not in f:
        f = BRAND_PRIV.sub(lambda m: m.group(1) + (SAC if m.group(2) == '"' else SAC.replace('"', "'")) + m.group(3), f, count=1)
    if 'href="/llms.txt"' not in f:
        f = SITEMAP.sub(lambda m: m.group(1) + f'<a href="/llms.txt" style="{SM_STYLE}">llms.txt</a>', f, count=1)
    s = head + f
    if s != o:
        open(path, "w", encoding="utf-8").write(s)
        changed += 1
print("pages changed:", changed)
