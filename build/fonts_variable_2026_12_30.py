#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-30
Purpose: Page speed. Pages loaded up to 10 font files (about 230 KB): four static weights of Inter and four of Plus
         Jakarta Sans among them. This switches the website to one variable file per family (Fontsource 6.0.1, latin
         subset, OFL), which covers every weight in a single request:
           Inter 400/500/600/700 (97 KB, 4 files)              -> inter-latin-wght-normal.woff2 (49 KB, 1 file)
           Plus Jakarta Sans 500/600/700/800 (49 KB, 4 files)  -> plus-jakarta-sans-latin-wght-normal.woff2 (28 KB)
         and trims the Arabic font used on /rajab, /shaban and /ramadhan to the full Arabic alphabet, vowel marks and
         digits (pyftsubset, all OpenType layout features kept):
           amiri-arabic-400-normal.woff2 (109 KB) -> amiri-arabic-core-400.woff2 (45 KB)
         It rewrites the @font-face rules in site/assets/site.css and site/assets/rajab.css, and the font preload tags
         in every page in site/ and in the page builders that write them. The old static files stay in the repo
         because the PDF and cover renderers in build/ still use them. Idempotent: safe to run again.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/fonts_variable_2026_12_30.py
       The new font files must already be in site/assets/fonts/web/ (they are committed with this script).
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
WEB = os.path.join(SITE, "assets", "fonts", "web")
NEW = ["inter-latin-wght-normal.woff2", "plus-jakarta-sans-latin-wght-normal.woff2", "amiri-arabic-core-400.woff2"]
for n in NEW:
    assert os.path.exists(os.path.join(WEB, n)), "missing font file: " + n

# No unicode-range, matching the static rules these replace, so glyph fallback behaves exactly as before.
INTER = ('@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;'
         'src:url(/assets/fonts/web/inter-latin-wght-normal.woff2) format("woff2-variations"),'
         'url(/assets/fonts/web/inter-latin-wght-normal.woff2) format("woff2")}')
JAKARTA = ('@font-face{font-family:"Plus Jakarta Sans";font-style:normal;font-weight:200 800;font-display:swap;'
           'src:url(/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2) format("woff2-variations"),'
           'url(/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2) format("woff2")}')

# 1. site.css: eight static rules -> two variable rules (first match of each family is replaced, the rest removed)
p = os.path.join(SITE, "assets", "site.css")
s = open(p, encoding="utf-8").read()
o = s
for fam, rule in (("Inter", INTER), ("Plus Jakarta Sans", JAKARTA)):
    pat = re.compile(r'@font-face\{font-family:"' + re.escape(fam) + r'";[^}]*?-latin-\d00-normal\.woff2[^}]*\}')
    hits = pat.findall(s)
    if hits:
        s = s.replace(hits[0], rule, 1)
        for h in hits[1:]:
            s = s.replace(h, "", 1)
if s != o:
    open(p, "w", encoding="utf-8").write(s)
    print("site.css: font faces replaced")

# 2. rajab.css: Arabic font file
p = os.path.join(SITE, "assets", "rajab.css")
s = open(p, encoding="utf-8").read()
if "amiri-arabic-400-normal.woff2" in s:
    open(p, "w", encoding="utf-8").write(s.replace("amiri-arabic-400-normal.woff2", "amiri-arabic-core-400.woff2"))
    print("rajab.css: Arabic font trimmed")

# 3. preload tags in pages and in the builders that write them
SWAP = [('href="/assets/fonts/web/inter-latin-400-normal.woff2" as="font"', 'href="/assets/fonts/web/inter-latin-wght-normal.woff2" as="font"'),
        ('href="/assets/fonts/web/plus-jakarta-sans-latin-800-normal.woff2" as="font"', 'href="/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2" as="font"'),
        ('href="/assets/fonts/web/amiri-arabic-400-normal.woff2" as="font"', 'href="/assets/fonts/web/amiri-arabic-core-400.woff2" as="font"')]
targets = glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True) + [os.path.join(ROOT, "build", b) for b in (
    "canada_page.py", "canada_calculator_page.py", "rajab_page.py", "shia_laws_page.py", "sacred_months_page.py",
    "canada_jobs_page.py", "perf_optimize.py")]
n = 0
for f in targets:
    s = open(f, encoding="utf-8").read()
    o = s
    for a, b in SWAP:
        s = s.replace(a, b)
    if s != o:
        open(f, "w", encoding="utf-8").write(s)
        n += 1
print("files with preloads updated:", n)
