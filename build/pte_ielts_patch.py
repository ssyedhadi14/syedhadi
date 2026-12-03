# Idempotent in-place patch: IELTS General Training section + Resources section on /pte-tef-preparation-guide
import re, json, html
F = "site/pte-tef-preparation-guide.html"
s = open(F, encoding="utf-8").read()
e = html.escape
if 'id="ielts"' in s:
    print("already patched"); raise SystemExit

# ---------- IELTS section
clb = [("10","8.5","8.0","7.5","7.5"),("9","8.0","7.0","7.0","7.0"),("8","7.5","6.5","6.5","6.5"),
       ("7","6.0","6.0","6.0","6.0"),("6","5.5","5.0","5.5","5.5"),("5","5.0","4.0","5.0","5.0"),("4","4.5","3.5","4.0","4.0")]
clb_rows = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td><td>{g}</td></tr>' for a,b,c,d,g in clb)

ielts = f'''<section class="bx-sec tp-sec tp-alt" id="ielts" aria-labelledby="ielts-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">For Canada and Australia, in English</span><h2 id="ielts-t" class="display">IELTS <span class="t1">General Training</span></h2><p>The English test most people already know. For migration you sit General Training, not Academic. It is accepted by IRCC for Express Entry and by Home Affairs for Australian skilled visas.</p></div>
  <h3 class="tp-h3">Prep training: the four sections</h3>
  <div class="tp-tw"><table class="tp-table"><thead><tr><th scope="col">Section</th><th scope="col">What you do</th><th scope="col">Length</th></tr></thead><tbody>
  <tr><th scope="row">Listening</th><td>40 questions across four recordings, such as conversations and talks. The audio plays once.</td><td>About 30 minutes</td></tr>
  <tr><th scope="row">Reading</th><td>40 questions on three sections of everyday and workplace texts, from notices and adverts to longer articles. Texts get harder as you go.</td><td>60 minutes</td></tr>
  <tr><th scope="row">Writing</th><td>Task 1: a letter of at least 150 words (formal, semi-formal or informal). Task 2: an essay of at least 250 words giving your view on a topic.</td><td>60 minutes</td></tr>
  <tr><th scope="row">Speaking</th><td>A face-to-face talk with an examiner: personal questions, a short talk on a cue card, then a deeper discussion.</td><td>11 to 14 minutes</td></tr></tbody></table></div>
  <p class="tp-note">Task 2 counts for about twice as much as Task 1 in the Writing score, so plan roughly 20 minutes for the letter and 40 for the essay.</p>

  <div class="tp-two">
    <div><h3 class="tp-h4">Cost in India</h3><ul class="tp-list"><li><b>INR 19,000</b> for IELTS General Training, the same as Academic, on computer or on paper, from 1 April 2026.</li><li>A one skill retake costs INR 12,650 and is available only for the computer test.</li><li>Rescheduling and re-mark fees are extra and depend on how early you ask. Check the fee page before you book.</li></ul></div>
    <div><h3 class="tp-h4">Timeline</h3><ul class="tp-list"><li><b>Results:</b> about 13 calendar days for the paper test and 3 to 5 business days for the computer test.</li><li><b>Validity:</b> immigration bodies generally want results under 2 years old on the day you apply.</li><li><b>My suggested prep:</b> 8 weeks if you already use English daily. Weeks 1 to 2: baseline test and the format. Weeks 3 to 5: one skill focus per week. Weeks 6 to 7: full timed mocks. Week 8: fix the weakest skill and book.</li></ul></div>
  </div>

  <h3 class="tp-h3">IELTS General Training scores and CLB levels</h3>
  <p>IRCC converts each of the four band scores to a CLB level. Express Entry uses the level for each skill, not your overall band.</p>
  <div class="tp-tw"><table class="tp-table"><thead><tr><th scope="col">CLB</th><th scope="col">Listening</th><th scope="col">Reading</th><th scope="col">Writing</th><th scope="col">Speaking</th></tr></thead><tbody>{clb_rows}</tbody></table></div>
  <p class="tp-note">For Australia, Home Affairs treats 6 in each skill as competent English (0 points), 7 as proficient (10 points) and 8 as superior (20 points). The overall band is the average of the four skills, rounded to the nearest half band.</p>

  <div class="tp-tips reveal"><b>9 band tips for IELTS General Training</b><p class="tp-note" style="margin:0 0 10px">A band 9 is rare, and for Canada CLB 9 (7 in most skills) and CLB 10 (7.5 to 8.5) already give you the top points. Treat these as a route to 8 and 9, not a promise.</p><ul class="tp-list">
  <li><b>Match the tone of the letter.</b> Formal letters open with Dear Sir or Madam and close with Yours faithfully. Semi-formal and informal ones use the person's name and a warmer close. A mismatch is a common way to lose marks.</li>
  <li><b>Cover every bullet point in Task 1.</b> Give each bullet its own short paragraph, state the purpose in the first line, and keep to the word count with a few extra words, not twice as many.</li>
  <li><b>Plan Task 2 for five minutes.</b> Answer every part of the question, give one clear position, and support each idea with a specific example from work, study or daily life.</li>
  <li><b>Use the 20 and 40 minute split.</b> Finish the letter first, then spend the remaining time on the essay and leave two minutes to check.</li>
  <li><b>Accuracy beats showy vocabulary.</b> A few well-chosen, correct phrases and a mix of simple and complex sentences score better than forced idioms with errors.</li>
  <li><b>In Listening, spelling and plurals count.</b> Check singular or plural, capital letters for names, and the word limit. Read the questions before each recording starts.</li>
  <li><b>In Reading, watch the clock.</b> Do not spend more than about 15 to 17 minutes on Section 1. Leave time for the long Section 3 passage, which carries the hardest questions.</li>
  <li><b>In Speaking, extend your answers.</b> Give an answer, a reason and an example. Keep talking through the whole cue card minute, and say so if you need a question repeated.</li>
  <li><b>Learn the public band descriptors.</b> They list exactly what examiners look for in each criterion, so you can mark your own practice letters and essays against them.</li></ul></div>
</div></section>

'''

# ---------- Resources section
mock = [
 ("IELTS", "British Council: free IELTS General Training practice tests", "Official sample tasks for General Training Reading with answer keys, plus the full free practice test hub for all four skills.", "takeielts.britishcouncil.org", "https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/general-training/reading"),
 ("IELTS", "IDP: IELTS General Training practice tests with answers", "Free official practice PDFs for Listening, Reading, Writing and Speaking, with downloadable answer keys.", "ielts.idp.com", "https://ielts.idp.com/srilanka/prepare/ielts-general-training-practice-tests"),
 ("PTE", "Pearson Smart Prep: free guided practice tests", "Free guided practice tests for PTE Academic and PTE Core with sample answers and feedback. You need a free myPTE account.", "pearsonpte.com", "https://www.pearsonpte.com/articles/practice-for-pte-smart-preps-guided-practice-tests/"),
 ("TEF", "Le français des affaires: official TEF sample tests", "The test maker's own sample papers and preparation page for the TEF, in French.", "lefrancaisdesaffaires.fr", "https://lefrancaisdesaffaires.fr/en/tests-diplomas/prepare-for-the-tef"),
 ("TEF", "TEF sample questions: reading and listening (PDF)", "Official example questions for the multiple choice reading and listening sections.", "lefrancaisdesaffaires.fr", "https://www.lefrancaisdesaffaires.fr/wp-content/uploads/2024/10/tef-exemples-epreuves-ce.pdf"),
 ("TEF", "TEF sample topics: speaking and writing (PDF)", "Official example topics for expression orale sections A and B, and for expression écrite.", "lefrancaisdesaffaires.fr", "https://www.lefrancaisdesaffaires.fr/wp-content/uploads/2024/10/tef-exemples-epreuve-eo.pdf"),
]
vids = [
 ("IELTS", "2EGiMjA8YzM", "IELTS Writing Task 1 General: Band 9 Structure + Samples", "How to use the question to structure a letter, with a full formal letter turned into an informal one."),
 ("IELTS", "BatxmusqHvc", "Master IELTS General Training Writing Task 1: Formal Letter", "A walkthrough of a common formal letter task and what a band 9 answer looks like."),
 ("IELTS", "f9JmWA2Hh5o", "IELTS Writing Task 2: Band 9 model essay, 4-paragraph structure", "A complete Task 2 model essay from reading the question to the conclusion."),
 ("IELTS", "nJJyilEPwpk", "What a Band 9 IELTS Speaking Test Actually Sounds Like", "A full speaking test so you can hear the pace, length and naturalness of a top-band answer."),
 ("PTE Core", "cVD3HjfHDjE", "PTE Core test format, scoring and tips from a Pearson expert", "The format of PTE Core, how it is scored and practical tips."),
 ("PTE Core", "Mf9AwHGX3Sk", "What is PTE Core? PTE Core vs PTE Academic", "How the Canada-focused PTE Core differs from PTE Academic."),
 ("TEF", "TMEw0m1kCvU", "TEF Canada: simulation of the speaking test", "A full speaking simulation made with Le français des affaires, covering both sections."),
 ("TEF", "cWJhUSsva-I", "TEF Canada Expression Orale: official exam simulation with NCLC 7+ answers", "A realistic oral exam simulation in French with answers at the level you need for NCLC 7."),
]
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
mock_cards = "".join(
    f'<a class="tp-rc reveal" href="{e(u)}" target="_blank" rel="noopener"><span class="tp-rtag">{e(tag)}</span><b>{e(t)}</b><p>{e(d)}</p><span class="tp-rgo">{e(dom)} {ARROW}</span></a>'
    for tag, t, d, dom, u in mock)
vid_cards = "".join(
    f'<a class="tp-vc reveal" href="https://www.youtube.com/watch?v={i}" target="_blank" rel="noopener"><span class="tp-vth"><img src="https://i.ytimg.com/vi/{i}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="tp-vpl" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></span><span class="tp-vb"><span class="tp-rtag">{e(tag)}</span><b>{e(t)}</b><p>{e(d)}</p><span class="tp-rgo">Watch on YouTube {ARROW}</span></span></a>'
    for tag, i, t, d in vids)
res = f'''<section class="bx-sec" id="resources" aria-labelledby="res-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Resources</span><h2 id="res-t" class="display">Free mock tests and <span class="t1">the best prep videos</span></h2><p>Every card below opens in a new tab. The mock tests are free from the test makers. A free account may be needed for some. The videos are on YouTube.</p></div>
  <h3 class="tp-h3">Free mock tests and sample papers</h3>
  <div class="tp-rgrid">{mock_cards}</div>
  <h3 class="tp-h3">Best preparation videos on YouTube</h3>
  <p class="tp-note" style="margin:0 0 14px">Picked for clear structure and full examples. Videos are made by third parties, so check that tips match the current test rules.</p>
  <div class="tp-vgrid">{vid_cards}</div>
</div></section>

'''

# ---------- insert
s = s.replace('<section class="bx-sec tp-sec tp-alt" id="plan"', ielts + '<section class="bx-sec tp-sec" id="plan"', 1)
s = s.replace('<section class="bx-sec" id="sources"', res + '<section class="bx-sec" id="sources"', 1)

# jump links
s = s.replace('<a href="#tef">TEF Canada</a><a href="#plan">', '<a href="#tef">TEF Canada</a><a href="#ielts">IELTS General</a><a href="#plan">', 1)
s = s.replace('<a href="#videos">Videos</a><a href="#faq">', '<a href="#videos">Videos</a><a href="#resources">Resources</a><a href="#faq">', 1)

# titles / H1 / description / date
old_t = "PTE Academic, PTE Core and TEF Canada Preparation Guide 2026"
new_t = "PTE, IELTS General and TEF Canada Preparation Guide 2026"
s = s.replace(old_t, new_t)
s = s.replace('PTE Academic, PTE Core and <span class="tg1">TEF Canada</span> preparation guide', 'PTE, IELTS General and <span class="tg1">TEF Canada</span> preparation guide', 1)
old_d = "PTE Academic, PTE Core or TEF Canada? The exact scores for each Australia and Canada PR points level, test formats, fees in India and a study plan."
new_d = "PTE, IELTS General or TEF Canada? Exact scores for each Australia and Canada PR points level, formats, fees in India, band 9 tips, free mock tests and videos."
s = s.replace(old_d, new_d)
s = s.replace("Updated 2 Dec 2026", "Updated 3 Dec 2026", 1)
s = s.replace('"dateModified":"2026-12-02"', '"dateModified":"2026-12-03"')
s = s.replace("Which test you need, the exact score for each points level, what is in each section, what it costs in India and how to prepare.", "Which test you need (PTE, IELTS General Training or TEF Canada), the exact score for each points level, what is in each section, what it costs in India, how to prepare and where to practise for free.", 1)

# FAQ html + json-ld
faqs = [
 ("Which IELTS do I need for Canada PR and Australia?", "Take IELTS General Training. IRCC accepts General Training for Express Entry, not Academic, and Home Affairs accepts either version. In India the test costs INR 19,000 from 1 April 2026, with results in 3 to 5 business days on computer or about 13 days on paper."),
 ("What IELTS band do I need for CLB 9 in Canada?", "For CLB 9 you need 8.0 in Listening, 7.0 in Reading, 7.0 in Writing and 7.0 in Speaking on General Training. CLB 10 needs 8.5, 8.0, 7.5 and 7.5. Express Entry uses each skill level, not the overall band, so a weak skill can cost points."),
 ("Where can I take free IELTS, PTE and TEF mock tests?", "The British Council and IDP publish free IELTS General Training practice tests. Pearson's Smart Prep has free guided practice tests for PTE Academic and PTE Core with a free myPTE account. Le français des affaires publishes official TEF sample papers. See the resources section of this guide for the links."),
]
faq_html = "".join(f'<details class="pr-faq"><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in faqs)
i = s.rfind("</details>", 0, s.find('<section class="bx-sec"><div class="wrap"><div class="pt-cta'))
assert i > 0
s = s[:i + len("</details>")] + faq_html + s[i + len("</details>"):]

m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
data = json.loads(m.group(2))
for n in data["@graph"]:
    if n.get("@type") == "FAQPage":
        for q, a in faqs:
            n["mainEntity"].append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
s = s[:m.start(2)] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + s[m.end(2):]

# css cache key
s = s.replace("test-prep.css?v=20261202a", "test-prep.css?v=20261203a")
open(F, "w", encoding="utf-8").write(s)

# CSS
c = "site/assets/test-prep.css"
t = open(c, encoding="utf-8").read()
t += '''
/* 2026-12-03 IELTS section, resources cards */
.tp-rgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:16px}
.tp-vgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.tp-rc,.tp-vc{display:flex;flex-direction:column;gap:8px;border:1px solid var(--line);border-radius:18px;background:var(--card);color:inherit;text-decoration:none;transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease}
.tp-rc{padding:20px}
.tp-rc:hover,.tp-vc:hover,.tp-rc:focus-visible,.tp-vc:focus-visible{transform:translateY(-3px);border-color:var(--accent);box-shadow:0 12px 30px rgba(20,20,60,.12)}
.tp-rc b,.tp-vb b{font-size:16px;line-height:1.3;letter-spacing:-.01em}
.tp-rc p,.tp-vb p{margin:0;font-size:14px;line-height:1.55;color:var(--ink-2);flex:1}
.tp-rtag{align-self:flex-start;font:700 10.5px "JetBrains Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);background:var(--bg-soft);border:1px solid var(--line);border-radius:999px;padding:3px 9px}
.tp-rgo{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:700;color:var(--accent)}
.tp-rgo svg{width:14px;height:14px}
.tp-vc{overflow:hidden}
.tp-vth{position:relative;display:block;aspect-ratio:16/10;overflow:hidden;background:#0b1020}
.tp-vth img{width:100%;height:100%;object-fit:cover;display:block}
.tp-vpl{position:absolute;inset:0;display:grid;place-items:center}
.tp-vpl svg{width:46px;height:46px;padding:11px 8px 11px 14px;border-radius:50%;background:rgba(255,255,255,.92);fill:#d52b1e;box-shadow:0 6px 18px rgba(0,0,0,.3)}
.tp-vb{display:flex;flex-direction:column;gap:8px;padding:14px 16px 18px;flex:1}
@media (max-width:1100px){.tp-vgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.tp-rgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.tp-vgrid,.tp-rgrid{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.tp-rc,.tp-vc{transition:none}.tp-rc:hover,.tp-vc:hover{transform:none}}
'''
open(c, "w", encoding="utf-8").write(t)

# sitemap
sm = open("site/sitemap.xml", encoding="utf-8").read()
sm = sm.replace("pte-tef-preparation-guide</loc><lastmod>2026-12-02</lastmod>", "pte-tef-preparation-guide</loc><lastmod>2026-12-03</lastmod>")
open("site/sitemap.xml", "w", encoding="utf-8").write(sm)
print("patched")
