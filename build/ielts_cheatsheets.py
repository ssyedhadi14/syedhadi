"""Builds the four one page IELTS General Training cheat sheets (Listening, Reading, Writing, Speaking)
as A4 PDFs in site/downloads/ielts/. Tips and tricks come from build/ielts_resources.py so the PDFs and
the page never disagree. Band tables match build/ielts_page.py.

Needs the local site server: (cd site && python3 -m http.server 8765) then
Run: python3 build/ielts_cheatsheets.py
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ielts_resources import SKILLS
from ielts_page import LISTEN_TABLE, READ_TABLE

ROOT = pathlib.Path(__file__).resolve().parent.parent
TMP = ROOT / "site" / "_cheat_tmp"
OUT = ROOT / "site" / "downloads" / "ielts"
BASE = "http://localhost:8765"
e = html.escape

EXTRA = {
    "listening": {
        "format": [("30 min", "plus 10 min to transfer on paper"), ("40", "questions"), ("4", "parts, heard once"), ("39", "correct for band 9")],
        "parts": [("Part 1", "Everyday conversation, often a form. Names, numbers, dates."), ("Part 2", "One speaker on an everyday topic. Maps and choices."),
                  ("Part 3", "Up to four people on study or training. Opinions."), ("Part 4", "A short lecture. Note completion, no break.")],
        "traps": ["Self-corrections: the last version the speaker gives is the answer.", "Every option in a multiple choice question is usually mentioned.",
                  "Over the word limit is wrong even if the meaning is right.", "A missed plural or one misspelt letter loses the whole mark.",
                  "Chasing a missed answer makes you lose the next one too."],
        "phrases_title": "Numbers and letters",
        "phrases": ["\"Oh\" = 0 in phone numbers", "\"Double five\" = 55, \"triple two\" = 222", "Dates: write 21 March or March 21", "Watch A/E/I, G/J, H, W, Y when spelt aloud", "Write numbers as digits, not words"],
    },
    "reading": {
        "format": [("60 min", "no extra transfer time"), ("40", "questions"), ("3", "sections, easier to harder"), ("40", "correct for band 9")],
        "parts": [("Section 1", "Two or three short everyday texts: ads, notices, timetables."), ("Section 2", "Two work texts: policies, job info, training."),
                  ("Section 3", "One long general interest text. The hardest part."), ("Timing", "About 15, 20 and 25 minutes. Keep 5 to check.")],
        "traps": ["FALSE means the text says the opposite; NOT GIVEN means it says nothing.", "Matching a word, not the meaning: the text paraphrases the question.",
                  "Qualifiers like all, some, only and never change TRUE into FALSE.", "Gap answers must be copied exactly as spelt in the text.",
                  "Spending 4 minutes on one hard question costs easier marks later."],
        "phrases_title": "Paraphrase spotting",
        "phrases": ["staff = employees = workers", "must = is required to = has to", "free = at no cost = complimentary", "before = prior to = in advance", "cannot = is not permitted to"],
    },
    "writing": {
        "format": [("60 min", "for both tasks"), ("150+", "words, Task 1 letter"), ("250+", "words, Task 2 essay"), ("2x", "Task 2 counts double")],
        "parts": [("Task Achievement", "All bullet points covered, right tone, clear purpose."), ("Coherence and Cohesion", "Clear paragraphs, logical order, accurate linking."),
                  ("Lexical Resource", "Precise, varied words, natural collocations, correct spelling."), ("Grammar", "Mixed sentence types, mostly error free, good punctuation.")],
        "traps": ["Missing or thin bullet points cap Task 1 at band 5.", "Switching between formal and informal tone in one letter.",
                  "Copying the question: copied words are not counted.", "Memorised paragraphs that do not answer the actual question.",
                  "No clear opinion in an opinion essay."],
        "phrases_title": "Letter openings and closings",
        "phrases": ["Formal: Dear Sir or Madam ... Yours faithfully", "Semi-formal: Dear Mr Patel ... Yours sincerely", "Informal: Dear Sam ... Best wishes",
                    "Purpose: I am writing to ... / I'm writing to let you know ...", "Essay: In my view ... / On the other hand ... / In conclusion ..."],
    },
    "speaking": {
        "format": [("11-14", "minutes in total"), ("3", "parts, face to face"), ("1 min", "to prepare Part 2"), ("2 min", "to talk in Part 2")],
        "parts": [("Fluency and Coherence", "Speak at length, ideas linked, few long pauses."), ("Lexical Resource", "Range of words, paraphrase when stuck, natural idioms."),
                  ("Grammar", "Range of structures, mostly error free sentences."), ("Pronunciation", "Clear sounds, natural stress and intonation.")],
        "traps": ["One word or one sentence answers in Part 1.", "Stopping before the examiner stops you in Part 2.",
                  "Memorised answers: examiners change the question to test them.", "Forcing rare words or idioms that do not fit.",
                  "Speaking too fast to sound fluent; clarity matters more."],
        "phrases_title": "Useful phrases",
        "phrases": ["Thinking time: That's an interesting question ...", "Clarify: Could you repeat the question, please?", "Opinion: I'd say that ... mainly because ...",
                    "Contrast: Having said that, ... / On the flip side ...", "Part 2 frame: what, when, where, who with, why it matters"],
    },
}
PLAN = {
    "listening": ["Format and Part 1 forms", "Distractors and multiple choice", "Maps and Part 4 notes", "Full timed test, review every error", "Dictation drill: numbers and spelling", "Second full test", "Fix your top 2 mistake types"],
    "reading": ["Scanning on short texts", "TRUE, FALSE, NOT GIVEN drill", "Headings and summaries", "Full 60 minute test", "Build a paraphrase list", "Second full test", "Timing plan: 15, 20, 25"],
    "writing": ["Letter structure and tone", "Openings, closings, linkers", "Essay structure and position", "Both tasks under time, AI marking", "Fix 3 grammar points", "Second timed attempt", "Compare with model answers"],
    "speaking": ["Part 1: answer, reason, example", "Part 2: 1 minute plan, 2 minute talk", "Part 3: opinion and contrast", "Full test with AI marking", "Record and cut fillers", "Second full test", "Read your band 8 samples aloud"],
}


def table(rows, head):
    return '<table><thead><tr><th>' + head[0] + '</th><th>' + head[1] + '</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table>"


def sheet(s):
    x = EXTRA[s["id"]]
    stats = "".join(f'<div class="stat"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in x["format"])
    parts_title = "Marking criteria, equal weight" if s["id"] in ("writing", "speaking") else "What is in each part"
    parts = "".join(f"<li><b>{e(a)}</b> {e(b)}</li>" for a, b in x["parts"])
    if s["id"] == "listening":
        side = '<h3>Correct out of 40 to band</h3>' + table(LISTEN_TABLE[:8], ("Correct", "Band"))
    elif s["id"] == "reading":
        side = '<h3>General Training, out of 40</h3>' + table(READ_TABLE[:8], ("Correct", "Band"))
    else:
        side = f'<h3>{e(x["phrases_title"])}</h3><ul class="ph">' + "".join(f"<li>{e(p)}</li>" for p in x["phrases"]) + "</ul>"
    extra_ph = "" if s["id"] in ("writing", "speaking") else f'<div class="box"><h3>{e(x["phrases_title"])}</h3><ul class="ph">' + "".join(f"<li>{e(p)}</li>" for p in x["phrases"]) + "</ul></div>"
    tips = "".join(f"<li>{e(t)}</li>" for t in s["tips"][:6])
    hacks = "".join(f"<li>{e(t)}</li>" for t in s["hacks"][:5])
    traps = "".join(f"<li>{e(t)}</li>" for t in x["traps"])
    plan = "".join(f'<li><span>Day {i + 1}</span>{e(t)}</li>' for i, t in enumerate(PLAN[s["id"]]))
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>IELTS General Training {s["name"]} cheat sheet</title>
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
</style></head><body><div class="pg">
<div class="hd"><div><div class="kick">IELTS General Training cheat sheet</div><h1>{s["name"]}, <i>band 9 edition</i></h1></div><div class="brand"><b>syedcreates.com/ielts</b>Course, mock tests and AI marking</div></div>
<p class="intro">{e(s["intro"])}</p>
<div class="stats">{stats}</div>
<div class="grid">
  <div class="box"><h3>{parts_title}</h3><ul class="pt">{parts}</ul></div>
  <div class="box">{side}</div>
</div>
<div class="grid">
  <div class="box t"><h3>Band 9 tips</h3><ul class="ok">{tips}</ul></div>
  <div class="box"><h3>Smart tricks</h3><ul class="st">{hacks}</ul></div>
</div>
<div class="grid">
  <div class="box w"><h3>Traps that cost marks</h3><ul class="no">{traps}</ul></div>
  {extra_ph or '<div class="box"><h3>Before test day</h3><ul class="ok"><li>Take at least two full timed mock tests.</li><li>Read every AI feedback report and fix the top 3 issues.</li><li>Sleep well and arrive 30 minutes early with your ID.</li></ul></div>'}
</div>
<div class="box plan"><h3>7 day action plan</h3><ol>{plan}</ol></div>
<div class="ft"><span>Practise with timed mock tests, instant bands and AI feedback at <b>syedcreates.com/ielts</b></span><span>Band tables are the official averages and usual conversions. Not affiliated with IELTS, IDP or the British Council.</span></div>
</div></body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    TMP.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    for s in SKILLS:
        (TMP / f"{s['id']}.html").write_text(sheet(s))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for s in SKILLS:
            pg.goto(f"{BASE}/_cheat_tmp/{s['id']}.html")
            pg.evaluate("document.fonts.ready.then(()=>Promise.all([...document.fonts].map(f=>f.load())))"); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const p=document.querySelector('.pg');return p.scrollHeight-p.clientHeight})()")
            out = OUT / f"ielts-{s['id']}-cheat-sheet.pdf"
            pg.pdf(path=str(out), format="A4", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            pages = len(PdfReader(str(out)).pages)
            pg.screenshot(path=f"/tmp/cheat_{s['id']}.png", full_page=True)
            print(f"{out.name}: {pages} page(s), overflow {over}px, {out.stat().st_size // 1024} KB")
            assert pages == 1 and over <= 0, "does not fit one page"
        b.close()
    for f in TMP.iterdir(): f.unlink()
    TMP.rmdir()


if __name__ == "__main__":
    main()
