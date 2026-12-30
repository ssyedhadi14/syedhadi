#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-30
Purpose: Page speed. Lighthouse flagged images far larger than they are shown:
           - the post byline photo (53 pages) is shown at 40 px but loaded the 720 px portrait (20 KB). It now uses
             /img/avatar.webp, which the nav already loads on every page, with an empty alt because the name is
             printed right beside it;
           - the AccuKnox and KubeArmor logos (testimonials on 71 pages, home) are 600 px wide but shown at 93 to
             153 px, so they get 320 px versions and a srcset (screens that need more still get the 600 px file);
           - the AccuKnox icon (160 px) is shown at 22 px, so it gets a 72 px version;
           - the home portrait is shown at 206 to 298 px, so it gets a 480 px version and a srcset.
         Writes the resized WebP files and rewrites the img tags in site/ and in the builders that write them
         (build/testimonials.py, build/thirtydays_build.py). Idempotent: safe to run again.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/images_resize_2026_12_30.py
"""
import glob
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
IMG = os.path.join(SITE, "img")


def variant(name, width, out):
    dst = os.path.join(IMG, out)
    if os.path.exists(dst):
        return
    im = Image.open(os.path.join(IMG, name))
    h = round(im.height * width / im.width)
    im.resize((width, h), Image.LANCZOS).save(dst, "WEBP", quality=86, method=6)
    print("made", out, (width, h), os.path.getsize(dst), "bytes")


for n in ("kubearmor-logo", "accuknox-logo", "accuknox-logo-white"):
    variant(n + ".webp", 320, n + "-320.webp")
variant("accuknox-icon.webp", 72, "accuknox-icon-72.webp")
variant("syed-hadi-2026.webp", 480, "syed-hadi-2026-480.webp")


def logo_srcset(m):
    tag, pre, path, name = m.group(0), m.group(1), m.group(2), m.group(3)
    if "srcset=" in tag:
        return tag
    w = re.search(r'width="(\d+)"', tag)
    shown = w.group(1) if w and int(w.group(1)) < 400 else "160"
    return tag.replace(f'src="{path}{name}.webp"',
                       f'src="{path}{name}-320.webp" srcset="{path}{name}-320.webp 320w, {path}{name}.webp 600w" sizes="{shown}px"', 1)


LOGO = re.compile(r'<img\b([^>]*?)src="(/?img/)(kubearmor-logo|accuknox-logo|accuknox-logo-white)\.webp"[^>]*>')
BYLINE = re.compile(r'(<div class="pt-meta"><img decoding="async" src=")/?img/syed-hadi-2026\.webp(") alt="Syed Hadi"')
ICON = re.compile(r'src="(/?img/)accuknox-icon\.webp"( alt="AccuKnox") width="160" height="160"')
FACE_OLD = '<img src="img/syed-hadi-2026.webp" alt="Syed Hadi, GTM and growth consultant for B2B SaaS and security startups" width="720" height="720" fetchpriority="high">'
FACE_NEW = ('<img src="img/syed-hadi-2026-480.webp" srcset="img/syed-hadi-2026-480.webp 480w, img/syed-hadi-2026.webp 720w" '
            'sizes="(max-width: 900px) 210px, 300px" alt="Syed Hadi, GTM and growth consultant for B2B SaaS and security startups" '
            'width="720" height="720" fetchpriority="high">')

changed = 0
for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    s = open(p, encoding="utf-8").read()
    o = s
    s = LOGO.sub(logo_srcset, s)
    s = BYLINE.sub(r'\1/img/avatar.webp\2 alt=""', s)
    s = ICON.sub(r'src="\1accuknox-icon-72.webp"\2 width="72" height="72"', s)
    s = s.replace(FACE_OLD, FACE_NEW)
    if s != o:
        open(p, "w", encoding="utf-8").write(s)
        changed += 1
print("pages updated:", changed)

# builders
b = os.path.join(ROOT, "build", "thirtydays_build.py")
s = open(b, encoding="utf-8").read()
s2 = s.replace('<div class="pt-meta"><img decoding="async" src="/img/syed-hadi-2026.webp" alt="Syed Hadi"',
               '<div class="pt-meta"><img decoding="async" src="/img/avatar.webp" alt=""')
if s2 != s:
    open(b, "w", encoding="utf-8").write(s2)
    print("thirtydays_build.py: byline uses the nav avatar")
b = os.path.join(ROOT, "build", "testimonials.py")
s = open(b, encoding="utf-8").read()
s2 = s.replace('<img src="/img/accuknox-logo.png" alt="AccuKnox" loading="lazy" height="28" width="118">',
               '<img src="/img/accuknox-logo-320.webp" srcset="/img/accuknox-logo-320.webp 320w, /img/accuknox-logo.webp 600w" sizes="118px" alt="AccuKnox" loading="lazy" height="28" width="118">')
s2 = s2.replace('<img src="/img/kubearmor-logo.png" alt="KubeArmor" loading="lazy" height="28" width="151">',
                '<img src="/img/kubearmor-logo-320.webp" srcset="/img/kubearmor-logo-320.webp 320w, /img/kubearmor-logo.webp 600w" sizes="151px" alt="KubeArmor" loading="lazy" height="28" width="151">')
if s2 != s:
    open(b, "w", encoding="utf-8").write(s2)
    print("testimonials.py: logos use the 320 px files with a srcset")
