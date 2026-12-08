#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-09
Purpose: Builds the four one page TEF Canada cheat sheets (listening, reading, writing, speaking) as A4
         PDFs in site/downloads/tef/, from build/tef_content.py so the PDFs and /tef never disagree.
Owner: Syed Hadi (syedcreates.com)
Usage: (cd site && python3 -m http.server 8765) then python3 build/tef_cheatsheets.py
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from tef_content import MODULES, NCLC

ROOT = pathlib.Path(__file__).resolve().parent.parent
TMP = ROOT / "site" / "_cheat_tmp"
OUT = ROOT / "site" / "downloads" / "tef"
BASE = "http://localhost:8765"
COL = {"co": 1, "ce": 2, "ee": 3, "eo": 4}
e = html.escape


def sheet(m):
    stats = "".join(f'<div class="stat"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in m["stats"])
    parts = "".join(f"<li><b>{e(a)}</b> {e(b)}</li>" for a, b in m["parts"])
    rows = "".join(f'<tr{" class=hl" if r[0] == 7 else ""}><td>NCLC {r[0]}{" target" if r[0] == 7 else ""}</td><td>{r[COL[m["id"]]][0]} to {r[COL[m["id"]]][1]}</td></tr>' for r in NCLC)
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    plan = "".join(f'<li><span>Day {i + 1}</span>{e(t)}</li>' for i, t in enumerate(m["week7"]))
    parts_title = "Marking criteria" if m["id"] == "ee" else "What is in this module"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>TEF Canada {e(m["en"])} cheat sheet</title>
<style>

@font-face{{font-family:"PJS";src:url(/assets/fonts/web/plus-jakarta-sans-latin-800-normal.woff2) format("woff2");font-weight:800}}
@font-face{{font-family:"PJS";src:url(/assets/fonts/web/plus-jakarta-sans-latin-700-normal.woff2) format("woff2");font-weight:700}}
@font-face{{font-family:"Inter";src:url(/assets/fonts/web/inter-latin-400-normal.woff2) format("woff2");font-weight:400}}
@font-face{{font-family:"Inter";src:url(/assets/fonts/web/inter-latin-600-normal.woff2) format("woff2");font-weight:600}}
@font-face{{font-family:"Inter";src:url(/assets/fonts/web/inter-latin-700-normal.woff2) format("woff2");font-weight:700}}
@font-face{{font-family:"InstrSerif";src:url(/assets/fonts/web/instrument-serif-latin-400-italic.woff2) format("woff2");font-style:italic}}
@font-face{{font-family:"Mono";src:url(/assets/fonts/web/jetbrains-mono-latin-500-normal.woff2) format("woff2")}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font:400 11.2px/1.4 Inter,sans-serif;color:#1b1a33;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:210mm;height:297mm;padding:11mm 13mm 8mm;display:flex;flex-direction:column;gap:9px;overflow:hidden}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid #5b3df5;padding-bottom:7px}}
.kick{{font:500 9px Mono,monospace;letter-spacing:.12em;text-transform:uppercase;color:#5b3df5}}
h1{{font:800 32px/1.05 PJS,sans-serif;margin:3px 0 0;letter-spacing:-.02em}}
h1 i{{font:italic 400 35px "InstrSerif",serif;color:#7c3aed;letter-spacing:0}}
.brand{{text-align:right;font-size:10.5px;color:#55537a}}.brand b{{display:block;font:700 14px PJS,sans-serif;color:#1b1a33}}
.intro{{margin:0;font-size:12px;color:#3b3960}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}}
.stat{{background:#5b3df5;color:#fff;border-radius:9px;padding:8px 11px}}.stat b{{display:block;font:800 22px/1.1 PJS,sans-serif}}.stat span{{font-size:10.5px;opacity:.9}}
.grid{{display:grid;grid-template-columns:1.25fr 1fr;gap:8px}}
.box{{border:1px solid #e2dff5;border-radius:10px;padding:9px 12px;background:#fff}}
.box.t{{background:#f6f4ff;border-color:#d9d2ff}}.box.w{{background:#fff7ed;border-color:#fed7aa}}
h3{{font:700 13.5px PJS,sans-serif;margin:0 0 4px;color:#1b1a33}}
ul,ol{{margin:0;padding:0;list-style:none}}
li{{position:relative;padding-left:15px;margin:3px 0}}
.ok li::before{{content:"\\2713";position:absolute;left:0;color:#16a34a;font-weight:700}}
.st li::before{{content:"\\2605";position:absolute;left:0;color:#5b3df5;font-size:9px;top:1px}}
.no li::before{{content:"\\2715";position:absolute;left:0;color:#dc2626;font-weight:700}}
.ph li::before{{content:"\\203A";position:absolute;left:2px;color:#5b3df5;font-weight:700}}
.pt li{{padding-left:0}}.pt b{{color:#5b3df5}}
table{{width:100%;border-collapse:collapse;font-size:11px}}th{{text-align:left;font:500 8.5px Mono,monospace;text-transform:uppercase;letter-spacing:.06em;color:#6b6890;border-bottom:1px solid #d9d2ff;padding:2px 4px}}
td{{padding:2.6px 4px;border-bottom:1px solid #eeebfb}}td:last-child{{font-weight:700}}
.plan ol{{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}}.plan li{{padding:6px 7px;margin:0;background:#f6f4ff;border-radius:7px;font-size:10.8px;line-height:1.3}}
.plan li span{{display:block;font:500 8px Mono,monospace;color:#5b3df5;text-transform:uppercase;letter-spacing:.06em;margin-bottom:2px}}
.ft{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:16px;font-size:9.6px;color:#6b6890;border-top:1px solid #e2dff5;padding-top:6px}}
.ft b{{color:#5b3df5}}

tr.hl td{{background:#ecfdf3;color:#166534;font-weight:700}}
.fr{{font-style:normal}}
</style></head><body><div class="pg">
<div class="hd"><div><div class="kick">TEF Canada cheat sheet: {e(m["name"])} ({m["code"]})</div><h1>{e(m["en"])}, <i>NCLC 7+ edition</i></h1></div><div class="brand"><b>syedcreates.com/tef</b>Scores, tips and study plan</div></div>
<p class="intro">{e(m["intro"])}</p>
<div class="stats">{stats}</div>
<div class="grid">
  <div class="box"><h3>{parts_title}</h3><ul class="pt">{parts}</ul></div>
  <div class="box"><h3>Score out of 699 to NCLC</h3><table><thead><tr><th>Level</th><th>{e(m["en"])} score</th></tr></thead><tbody>{rows}</tbody></table></div>
</div>
<div class="grid">
  <div class="box t"><h3>NCLC 7+ tips</h3><ul class="ok">{li(m["tips"])}</ul></div>
  <div class="box"><h3>Smart tricks</h3><ul class="st">{li(m["hacks"])}</ul></div>
</div>
<div class="grid">
  <div class="box w"><h3>Traps that cost points</h3><ul class="no">{li(m["traps"])}</ul></div>
  <div class="box"><h3>{e(m["phrases_title"])}</h3><ul class="ph" lang="fr">{li(m["phrases"])}</ul></div>
</div>
<div class="box plan"><h3>7 day action plan</h3><ol>{plan}</ol></div>
<div class="ft"><span>Videos, score checker and the 8 week plan at <b>syedcreates.com/tef</b></span><span>NCLC table: IRCC, tests from 11 Dec 2023. Not affiliated with Le français des affaires or IRCC.</span></div>
</div></body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    TMP.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    for m in MODULES:
        (TMP / f"tef-{m['id']}.html").write_text(sheet(m), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for m in MODULES:
            pg.goto(f"{BASE}/_cheat_tmp/tef-{m['id']}.html")
            pg.evaluate("document.fonts.ready.then(()=>Promise.all([...document.fonts].map(f=>f.load())))"); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const p=document.querySelector('.pg');return p.scrollHeight-p.clientHeight})()")
            out = OUT / f"tef-{m['id']}-cheat-sheet.pdf"
            pg.pdf(path=str(out), format="A4", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            pages = len(PdfReader(str(out)).pages)
            pg.screenshot(path=f"/tmp/tef_cheat_{m['id']}.png", full_page=True)
            print(f"{out.name}: {pages} page(s), overflow {over}px, {out.stat().st_size // 1024} KB")
            assert pages == 1 and over <= 0, "does not fit one page"
        b.close()
    for f in TMP.iterdir(): f.unlink()
    TMP.rmdir()


if __name__ == "__main__":
    main()
