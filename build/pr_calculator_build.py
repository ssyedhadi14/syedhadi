#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-01
# Purpose: Build site/pr-points-calculator.html (Australia PR points + Canada CRS calculators, resources, FAQs)
#          from the salary-calculator page template, plus the two calculator cover images.
# Owner: Syed Hadi
# Usage: python3 build/pr_calculator_build.py
import html, json, os, re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
URL = "https://syedcreates.com/pr-points-calculator"
TODAY = "2026-12-01"
TITLE = "Australia PR Points and Canada CRS Calculator 2026"
DESC = "Free Australia PR points calculator (189, 190, 491) and Canada CRS calculator with the 3 Nov 2026 rules. Get your best visa route and an emailed report."
esc = lambda s: html.escape(s, quote=True)

# ---------- covers ----------
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FR = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
OG = os.path.join(SITE, "img", "covers", "og")


# Covers now come from build/covers (light house style): python3 build/covers/render.py pr-points-calculator
def cover(name, kicker, title, sub, accent):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (13, 11, 26))
    d = ImageDraw.Draw(im)
    for r in range(520, 0, -8):
        a = (520 - r) / 520
        col = tuple(int(13 + (c - 13) * a * 0.5) for c in accent)
        d.ellipse((W - 240 - r, -140 - r, W - 240 + r, -140 + r), fill=col)
    d.text((70, 118), kicker.upper(), font=ImageFont.truetype(FR, 28), fill=(201, 191, 255))
    fb = ImageFont.truetype(FB, 76)
    y = 176
    for ln in title.split("\n"):
        d.text((70, y), ln, font=fb, fill=(255, 255, 255)); y += 92
    d.text((70, y + 18), sub, font=ImageFont.truetype(FR, 32), fill=(217, 211, 255))
    d.rounded_rectangle((70, 520, 330, 572), 26, fill=accent)
    d.text((200, 546), "Free calculator", font=ImageFont.truetype(FB, 24), fill=(255, 255, 255), anchor="mm")
    d.text((1130, 546), "syedcreates.com", font=ImageFont.truetype(FR, 24), fill=(167, 159, 208), anchor="rm")
    im.save(os.path.join(OG, name + ".webp"), "WEBP", quality=84)
    im.resize((800, 420), Image.LANCZOS).save(os.path.join(OG, name + "-800.webp"), "WEBP", quality=82)
    im.save(os.path.join(OG, name + ".jpg"), "JPEG", quality=86, optimize=True, progressive=True)



# ---------- flags ----------
FLAG_AU = ('<svg class="pr-flag" viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="30" fill="#012169"/>'
           '<path d="M0 0l30 15M30 0L0 15" stroke="#fff" stroke-width="3"/><path d="M0 0l30 15M30 0L0 15" stroke="#e4002b" stroke-width="1.2"/>'
           '<path d="M15 0v15M0 7.5h30" stroke="#fff" stroke-width="5"/><path d="M15 0v15M0 7.5h30" stroke="#e4002b" stroke-width="3"/>'
           '<g fill="#fff"><circle cx="15" cy="23" r="3.2"/><circle cx="45" cy="5" r="1.4"/><circle cx="38" cy="13" r="1.4"/><circle cx="52" cy="11" r="1.4"/><circle cx="45" cy="25" r="1.6"/><circle cx="48.5" cy="16.5" r=".8"/></g></svg>')
FLAG_CA = ('<svg class="pr-flag" viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="30" fill="#fff"/><rect width="15" height="30" fill="#d52b1e"/><rect x="45" width="15" height="30" fill="#d52b1e"/>'
           '<path fill="#d52b1e" d="M30 4.5l1.8 3.4 2-.9-.8 4.6 2.6-2.8.5 1.6 2.6-.5-.9 2.9 1.2.6-4.4 3.6.5 1.6-4.3-.5.1 4.4h-1.6l.1-4.4-4.3.5.5-1.6-4.4-3.6 1.2-.6-.9-2.9 2.6.5.5-1.6 2.6 2.8-.8-4.6 2 .9z"/></svg>')


def opt(pairs, sel=None):
    return "".join(f'<option value="{v}"{" selected" if v == sel else ""}>{esc(t)}</option>' for v, t in pairs)


YEARS10 = [(str(i), f"{i} year" + ("" if i == 1 else "s") if i < 10 else "10 or more") for i in range(0, 11)]
CLB = [(str(i), (f"CLB {i}" if i < 10 else "CLB 10 or higher") if i >= 4 else "Below CLB 4") for i in (3, 4, 5, 6, 7, 8, 9, 10)]

AU_FORM = f'''<form id="au-form" class="pr-form" autocomplete="off" onsubmit="return false">
  <fieldset><legend>About you</legend>
    <label>Age on the day you expect an invitation<input type="number" name="age" min="16" max="60" placeholder="For example 29" inputmode="numeric"><small class="pr-hint">Points change at 25, 33, 40 and 45, so use your age on the likely invitation date.</small></label>
    <label>Nominated occupation<input type="text" name="occ" maxlength="80" placeholder="For example Software Engineer (ANZSCO 261313)"><small class="pr-hint">Use the occupation on your skills assessment.</small></label>
    <label>Which list is your occupation on?<select name="list">{opt([("mltssl","MLTSSL (medium and long-term)"),("stsol","STSOL (short-term)"),("rol","ROL (regional only)"),("unsure","Not sure")],"mltssl")}</select><small class="pr-hint">Check it on the Home Affairs skilled occupation list linked in Resources below.</small></label>
    <label>Open to living in regional Australia for 3 years?<select name="regionalok">{opt([("yes","Yes"),("no","No")],"yes")}</select><small class="pr-hint">Needed for subclass 491. Regional means anywhere outside Sydney, Melbourne and Brisbane.</small></label>
  </fieldset>
  <fieldset><legend>English</legend>
    <label>Your English level<select name="english">{opt([("competent","Competent (IELTS 6 in each band or equivalent)"),("proficient","Proficient (IELTS 7 in each band or equivalent)"),("superior","Superior (IELTS 8 in each band or equivalent)")],"proficient")}</select><small class="pr-hint">Your lowest band decides the level. IELTS 8, 7.5, 7, 8 counts as Proficient, not Superior.</small></label>
  </fieldset>
  <fieldset><legend>Skilled work in the last 10 years</legend>
    <label>Outside Australia<select name="over">{opt([(v,t) for v,t in YEARS10],"3")}</select></label>
    <label>In Australia<select name="inaus">{opt([(v,t) for v,t in YEARS10],"0")}</select></label><small class="pr-hint">Paid work of 20+ hours a week in your nominated or a closely related occupation, after your assessed skill level date.</small>
  </fieldset>
  <fieldset><legend>Education</legend>
    <label>Highest qualification<select name="edu">{opt([("phd","Doctorate"),("bachelor","Bachelor or Master degree"),("diploma","Australian diploma or trade qualification"),("recognised","Qualification recognised by your assessing authority"),("none","None of these")],"bachelor")}</select><small class="pr-hint">Pick your highest qualification only. Overseas degrees need to be recognised by your assessing authority.</small></label>
    <div class="pr-checks">
      <label class="pr-check"><input type="checkbox" name="specialist"> Masters by research or PhD from an Australian institution in STEM or ICT</label>
      <label class="pr-check"><input type="checkbox" name="ausstudy"> Meets the Australian study requirement (2 academic years)</label>
      <label class="pr-check"><input type="checkbox" name="regionalstudy"> Studied in regional Australia</label>
      <label class="pr-check"><input type="checkbox" name="py"> Completed a Professional Year in Australia</label>
      <label class="pr-check"><input type="checkbox" name="naati"> NAATI credentialled community language</label>
    </div>
  </fieldset>
  <fieldset><legend>Partner</legend>
    <label>Your situation<select name="partner">{opt([("single","Single, or partner is an Australian citizen or PR"),("skilled","Partner is under 45, has Competent English and a skills assessment"),("english","Partner has Competent English only"),("none","Partner does not meet either")],"single")}</select><small class="pr-hint">A skilled partner needs a skills assessment in an occupation on the same list as yours.</small></label>
  </fieldset>
</form>'''

CA_FORM = f'''<form id="ca-form" class="pr-form" autocomplete="off" onsubmit="return false">
  <fieldset><legend>About you</legend>
    <label>Marital status<select name="marital">{opt([("single","Single, or spouse is Canadian or not coming"),("spouse","Married or common-law, spouse is coming with you")],"single")}</select><small class="pr-hint">If your spouse is a Canadian citizen or PR, or is not coming, choose the first option.</small></label>
    <label>Age<input type="number" name="age" min="16" max="60" placeholder="For example 29" inputmode="numeric"><small class="pr-hint">Your age on the day you would be invited.</small></label>
    <label>Highest education (with ECA if from outside Canada)<select name="edu">{opt([("none","Less than secondary school"),("secondary","Secondary school"),("oneyear","One-year post-secondary program"),("twoyear","Two-year post-secondary program"),("bachelor","Bachelor's degree or 3+ year program"),("two","Two or more credentials, one of them 3+ years"),("masters","Master's or professional degree"),("phd","Doctoral degree (PhD)")],"bachelor")}</select><small class="pr-hint">Credentials from outside Canada need an Educational Credential Assessment (ECA).</small></label>
  </fieldset>
  <fieldset><legend>English test (CLB for each ability)</legend>
    <div class="pr-4">
      <label>Speaking<select name="l_s">{opt(CLB,"9")}</select></label>
      <label>Listening<select name="l_l">{opt(CLB,"9")}</select></label>
      <label>Reading<select name="l_r">{opt(CLB,"8")}</select></label>
      <label>Writing<select name="l_w">{opt(CLB,"8")}</select></label>
    </div><small class="pr-hint">Convert IELTS General, CELPIP or PTE Core scores with the official equivalency chart. For example IELTS General 7 in speaking is CLB 9.</small>
    <label>French (NCLC, lowest of the four abilities)<select name="french">{opt([("0","No French test")]+[(str(i),f"NCLC {i}" if i<10 else "NCLC 10 or higher") for i in range(4,11)],"0")}</select><small class="pr-hint">TEF Canada or TCF Canada. Leave as no test if you have not taken one.</small></label>
  </fieldset>
  <fieldset><legend>Work</legend>
    <label>Skilled work in Canada (TEER 0 to 3, last 10 years)<select name="cwe">{opt([("0","None or under 1 year"),("1","1 year"),("2","2 years"),("3","3 years"),("4","4 years"),("5","5 years or more")],"0")}</select><small class="pr-hint">Paid work in Canada, full-time or equal part-time, in TEER 0 to 3 jobs. Self-employment and full-time study periods do not count.</small></label>
    <label>Was 12+ months of it in a high-wage occupation?<select name="hw">{opt([("0","No, or not sure"),("20","Yes, median wage 1.3x to 1.5x the average"),("40","Yes, median wage 1.5x to 2x the average"),("70","Yes, median wage 2x the average or more")],"0")}</select><small class="pr-hint">Look up your NOC code on the IRCC high-wage occupations list linked below.</small></label>
    <label>Job offer in Canada<select name="offer">{opt([("0","None, or not a high-wage occupation"),("50","High-wage, 1.3x to under 1.5x"),("70","High-wage, 1.5x to under 2x"),("100","High-wage, 2x or more")],"0")}</select><small class="pr-hint">Points depend on the occupation&#39;s median wage tier, not the salary in your offer.</small></label>
    <label>Skilled work outside Canada (last 10 years)<select name="fwe">{opt([("0","None or under 1 year"),("1","1 year"),("2","2 years"),("3","3 years or more")],"3")}</select><small class="pr-hint">Skilled work outside Canada in the last 10 years. It only adds points when combined with good language scores or Canadian work.</small></label>
    <label>Main occupation<input type="text" name="occ" maxlength="80" placeholder="For example Software Developer (NOC 21232)"></label>
    <label>Its NOC 2021 TEER level<select name="teer">{opt([("01","TEER 0 or 1 (managers, degree jobs)"),("23","TEER 2 or 3 (diploma, trades, apprenticeship)"),("45","TEER 4 or 5")],"01")}</select><small class="pr-hint">Find your 5 digit NOC code and TEER on the NOC 2021 website.</small></label>
    <label>2026 Express Entry category it fits<select name="cat">{opt([("","None or not sure"),("health","Health care and social services"),("stem","STEM"),("trades","Trades"),("education","Education"),("transport","Transport"),("doctor","Medical doctor with Canadian work experience"),("research","Researcher with Canadian work experience"),("senior","Senior manager with Canadian work experience"),("military","Skilled military recruit (CAF job offer)")],"")}</select><small class="pr-hint">Category rounds need at least 1 year of experience in an eligible occupation.</small></label>
    <div class="pr-2">
      <label>Skilled trade occupation?<select name="trade">{opt([("no","No"),("yes","Yes")],"no")}</select></label>
      <label>Canadian certificate of qualification?<select name="cert">{opt([("no","No"),("yes","Yes")],"no")}</select></label>
    </div>
  </fieldset>
  <fieldset id="ca-spouse" hidden><legend>Your spouse or partner</legend>
    <label>Their education<select name="sp_edu">{opt([("none","Less than secondary school"),("secondary","Secondary school"),("oneyear","One-year program"),("twoyear","Two-year program"),("bachelor","Bachelor's or 3+ year program"),("two","Two or more credentials"),("masters","Master's or professional degree"),("phd","Doctoral degree")],"bachelor")}</select></label>
    <label>Their English (lowest CLB)<select name="sp_clb">{opt([("0","No test")]+CLB[1:],"0")}</select></label>
    <label>Their skilled work in Canada<select name="sp_cwe">{opt([("0","None"),("1","1 year"),("2","2 years"),("3","3 years"),("4","4 years"),("5","5 years or more")],"0")}</select></label>
  </fieldset>
  <fieldset><legend>Additional points</legend>
    <div class="pr-2">
      <label>Provincial nomination?<select name="pnp">{opt([("no","No"),("yes","Yes")],"no")}</select></label>
      <label>Brother or sister in Canada (citizen or PR, 18+)?<select name="sibling">{opt([("no","No"),("yes","Yes")],"no")}</select></label>
    </div>
    <label>Post-secondary study in Canada<select name="study">{opt([("0","None"),("15","1 or 2 year credential"),("30","3 years or more")],"0")}</select><small class="pr-hint">A credential earned in Canada after at least 8 months of full-time study there.</small></label>
  </fieldset>
</form>'''


# ---------- eye-icon points tiers (official tables) ----------
EYE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>'


def tbl(head, rows):
    h = "".join(f"<th scope=\"col\">{esc(x)}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="pr-tw"><table class="pr-tiers"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def legend(key, title, body):
    return (f'<legend><span>{esc(title)}</span><button type="button" class="pr-eye" aria-expanded="false" aria-controls="tiers-{key}" title="See how points are awarded">{EYE_SVG}<span>Points</span></button></legend>'
            f'<div class="pr-info" id="tiers-{key}" hidden><b class="pr-info-h">How points are awarded: {esc(title.lower())}</b>{body}</div>')


AU_INFO = {
    "About you": ("au-about", "About you",
        tbl(["Age when invited", "Points"], [["18 to 24", 25], ["25 to 32", 30], ["33 to 39", 25], ["40 to 44", 15], ["45 or older", "Not eligible"]])
        + tbl(["Occupation list", "Subclasses open to you"], [["MLTSSL", "189, 190, 491"], ["STSOL", "190, 491"], ["ROL", "491 only"]])
        + tbl(["Nomination", "Extra points"], [["Subclass 190 (state or territory)", 5], ["Subclass 491 (state, territory or eligible family)", 15]])
        + '<p class="pr-info-n">Age counts on the day you are invited, not when you lodge your EOI.</p>'),
    "English": ("au-english", "English",
        tbl(["Level", "IELTS (each band)", "PTE Academic L / R / S / W", "Points"], [["Competent (minimum)", "6", "47 / 48 / 54 / 51", 0], ["Proficient", "7", "58 / 59 / 76 / 69", 10], ["Superior", "8", "69 / 70 / 88 / 85", 20]])
        + '<p class="pr-info-n">PTE Academic scores apply to tests taken on or after 7 August 2025. Older PTE results used 50, 65 and 79 in each skill. TOEFL iBT, Cambridge C1 Advanced, OET and LANGUAGECERT Academic are also accepted. <a href="/pte-tef-preparation-guide">PTE and TEF preparation guide</a>.</p>'),
    "Skilled work in the last 10 years": ("au-work", "Skilled work",
        tbl(["Outside Australia", "Points"], [["Under 3 years", 0], ["3 to under 5 years", 5], ["5 to under 8 years", 10], ["8 to 10 years", 15]])
        + tbl(["In Australia", "Points"], [["Under 1 year", 0], ["1 to under 3 years", 5], ["3 to under 5 years", 10], ["5 to under 8 years", 15], ["8 to 10 years", 20]])
        + '<p class="pr-info-n">Both together are capped at 20 points. Only work in your nominated or a closely related occupation, after your skill level date, counts.</p>'),
    "Education": ("au-edu", "Education",
        tbl(["Qualification (highest only)", "Points"], [["Doctorate", 20], ["Bachelor or Master degree", 15], ["Australian diploma or trade qualification", 10], ["Award or qualification recognised by your assessing authority", 10]])
        + tbl(["Extra study and skills (each one you meet)", "Points"], [["Specialist education: Masters by research or PhD from an Australian institution in STEM or ICT", 10], ["Australian study requirement (at least 2 academic years)", 5], ["Study in regional Australia", 5], ["Professional Year in Australia", 5], ["NAATI credentialled community language", 5]])),
    "Partner": ("au-partner", "Partner",
        tbl(["Your situation", "Points"], [["Single, or partner is an Australian citizen or PR", 10], ["Partner under 45, Competent English and a positive skills assessment", 10], ["Partner has Competent English only", 5], ["Partner meets neither", 0]])),
}
CA_INFO = {
    "About you": ("ca-about", "Age and education",
        tbl(["Age", "With spouse", "Without spouse"], [["17 or under", 0, 0], ["18", 90, 99], ["19", 95, 105], ["20 to 29", 100, 110], ["30", 95, 105], ["31", 90, 99], ["32", 85, 94], ["33", 80, 88], ["34", 75, 83], ["35", 70, 77], ["36", 65, 72], ["37", 60, 66], ["38", 55, 61], ["39", 50, 55], ["40", 45, 50], ["41", 35, 39], ["42", 25, 28], ["43", 15, 17], ["44", 5, 6], ["45 or older", 0, 0]])
        + tbl(["Education", "With spouse", "Without spouse"], [["Less than secondary school", 0, 0], ["Secondary school", 28, 30], ["One-year post-secondary", 84, 90], ["Two-year post-secondary", 91, 98], ["Bachelor's or 3+ year program", 112, 120], ["Two or more credentials, one 3+ years", 119, 128], ["Master's or professional degree", 126, 135], ["Doctoral degree", 140, 150]])),
    "English test (CLB for each ability)": ("ca-lang", "Language",
        tbl(["First language, per ability", "With spouse", "Without spouse"], [["Below CLB 4", 0, 0], ["CLB 4 or 5", 6, 6], ["CLB 6", 8, 9], ["CLB 7", 16, 17], ["CLB 8", 22, 23], ["CLB 9", 29, 31], ["CLB 10 or more", 32, 34]])
        + tbl(["Second language (French), per ability", "Points"], [["NCLC 4 or lower", 0], ["NCLC 5 or 6", 1], ["NCLC 7 or 8", 3], ["NCLC 9 or more", 6]])
        + tbl(["French bonus (NCLC 7+ in all four)", "Points"], [["English CLB 4 or lower, or no English test", 25], ["English CLB 5 or higher in all four", 50]])
        + '<p class="pr-info-n">Second language points are capped at 22 with a spouse and 24 without. Speaking, listening, reading and writing are scored separately.</p>'),
    "Work": ("ca-work", "Work and job offer",
        tbl(["Canadian work (work-length)", "With spouse", "Without spouse"], [["Under 1 year", 0, 0], ["1 year", 35, 40], ["2 years", 46, 53], ["3 years", 56, 64], ["4 years", 63, 72], ["5 years or more", 70, 80]])
        + tbl(["High-wage bonus (12+ months)", "Points"], [["Occupation median wage 1.3x to 1.5x the average", 20], ["1.5x to 2x the average", 40], ["2x the average or more", 70]])
        + tbl(["Job offer in a high-wage occupation", "Points"], [["1.3x to under 1.5x", 50], ["1.5x to under 2x", 70], ["2x or more", 100]])
        + '<p class="pr-info-n">Since 3 November 2026 these sit in the Labour Market Integration factor: you get work-length plus the high-wage bonus, or the job offer points, whichever is higher. Maximum 150 (140 with a spouse). No LMIA is needed.</p>'
        + tbl(["Skill transferability with language", "CLB 7-8", "CLB 9+"], [["Post-secondary credential (1 year or more) and language", 13, 25], ["Two or more credentials, master's or PhD and language", 25, 50], ["1 or 2 years of work outside Canada and language", 13, 25], ["3+ years of work outside Canada and language", 25, 50]])
        + tbl(["Skill transferability with Canadian work", "1 year", "2+ years"], [["Post-secondary credential (1 year or more)", 13, 25], ["Two or more credentials, master's or PhD", 25, 50], ["1 or 2 years of work outside Canada", 13, 25], ["3+ years of work outside Canada", 25, 50]])
        + tbl(["Certificate of qualification (trades)", "Points"], [["CLB 5 or 6 in all four (one under 7)", 25], ["CLB 7 or more in all four", 50]])
        + '<p class="pr-info-n">Education, foreign work and certificate groups are each capped at 50, and skill transferability overall at 100.</p>'),
    "Your spouse or partner": ("ca-spouse", "Spouse or partner",
        tbl(["Spouse education", "Points"], [["Less than secondary school", 0], ["Secondary school", 2], ["One-year program", 6], ["Two-year program", 7], ["Bachelor's or 3+ year program", 8], ["Two or more credentials", 9], ["Master's, professional or doctoral degree", 10]])
        + tbl(["Spouse language, per ability", "Points"], [["CLB 4 or lower", 0], ["CLB 5 or 6", 1], ["CLB 7 or 8", 3], ["CLB 9 or more", 5]])
        + tbl(["Spouse skilled work in Canada", "Points"], [["None or under 1 year", 0], ["1 year", 5], ["2 years", 7], ["3 years", 8], ["4 years", 9], ["5 years or more", 10]])),
    "Additional points": ("ca-add", "Additional points",
        tbl(["Factor", "Points"], [["Provincial or territorial nomination", 600], ["Post-secondary study in Canada, 1 or 2 years", 15], ["Post-secondary study in Canada, 3 years or more", 30], ["Brother or sister in Canada (citizen or PR, 18+)", 15]])
        + '<p class="pr-info-n">Additional points are capped at 600, so a nomination already reaches the cap on its own.</p>'),
}


def add_eyes(form, info):
    for leg, (key, title, body) in info.items():
        old = f"<legend>{leg}</legend>"
        assert old in form, leg
        form = form.replace(old, legend(key, leg, body), 1)
    return form


AU_FORM = add_eyes(AU_FORM, AU_INFO)
CA_FORM = add_eyes(CA_FORM, CA_INFO)


# ---------- Videos (verified IDs, click to load, youtube-nocookie) ----------
VIDEOS = {
  "australia": [
    ("e70Htl4gJwo", "How to calculate points for Australia PR 2026", "Your Migration Partner", "2026-08-17",
     "Walks through the official points table for subclass 189, 190 and 491: age, English, work, study and partner points."),
    ("3sEI6gtTy5s", "189 invitation round October 2026: 20,000 invited", "Nationwide Migration and Education", "2026-11-16",
     "Points needed by occupation in the 15 October 2026 round, and next steps if you were or were not invited."),
  ],
  "canada": [
    ("BTCorJ8gfyA", "IRCC Explains: What is Express Entry?", "Immigration, Refugees and Citizenship Canada", "2024-06-27",
     "Official IRCC explainer on how the Express Entry pool and the three federal programs fit together."),
    ("09s9AbqsWMQ", "IRCC Explains: How does the Express Entry points-based system work?", "Immigration, Refugees and Citizenship Canada", "2024-08-23",
     "How the CRS ranks you against everyone else in the pool. Recorded before the 3 November 2026 changes, the basics still apply."),
    ("79zSjQSsO8E", "IRCC Explains: How do category-based rounds work?", "Immigration, Refugees and Citizenship Canada", "2024-08-16",
     "Why a French, STEM or health care match can get you invited with a lower score than general rounds."),
  ],
  "tests": [
    ("dQJXv9fFEQQ", "All you need to know about PTE Core", "Pearson", "2024-08-19",
     "Pearson's own walkthrough of the PTE Core format, the English test IRCC accepts alongside IELTS General and CELPIP."),
    ("bofr3MpMMlQ", "TEF Canada presentation (English)", "Le français des affaires, CCI Paris Ile-de-France", "2021-06-02",
     "The test maker explains the four TEF Canada sections. Scores now use the December 2023 NCLC tables."),
  ],
}
PLAY = '<span class="yt-play" aria-hidden="true"><span><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></span>'
def vcard(v):
    vid, title, ch, date, desc = v
    t = title.replace('"', "&quot;")
    return (f'<article class="yt-card reveal"><div class="yt-frame" data-id="{vid}" data-title="{t}" role="button" tabindex="0" aria-label="Play video: {t}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{t}, video thumbnail" width="480" height="360" loading="lazy" decoding="async">{PLAY}</div>'
            f'<div class="yt-body"><small>{ch}</small><b>{title}</b><p>{desc}</p></div></article>')
def vrow(key, flag, label):
    return f'<div class="pr-vrow"><h3 class="pr-vh">{flag}<span>{label}</span></h3><div class="yt-grid pr-vgrid">{"".join(vcard(v) for v in VIDEOS[key])}</div></div>'
def video_schema():
    out = []
    for key in VIDEOS:
        for vid, title, ch, date, desc in VIDEOS[key]:
            out.append({"@type": "VideoObject", "name": title, "description": desc, "uploadDate": date,
                        "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                        "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/watch?v={vid}",
                        "author": {"@type": "Organization", "name": ch}})
    return out

def mailbox(which, label):
    return f'''<div class="pr-dl"><div><b>Download your {label} report</b><p>A4 PDF with your score, the recommended route, every factor and the official links. Made on your device, nothing is uploaded.</p></div><button type="button" class="btn btn-primary" data-pr-pdf="{which}"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M5 21h14"/></svg> Download PDF</button><p class="pr-dl-msg" role="status" aria-live="polite"></p></div>
<form class="pr-mail" data-pr-mail="{which}" novalidate>
  <b>Email me this {label} report</b>
  <p>Your score, the recommended route, the full breakdown and the official links, in one email.</p>
  <div class="pr-2"><label class="pr-lab">Name<input type="text" name="name" maxlength="60" placeholder="First name (optional)" autocomplete="given-name"></label>
  <label class="pr-lab">Email<input type="email" name="email" maxlength="200" placeholder="you@example.com" autocomplete="email" required></label></div>
  <label class="pr-check"><input type="checkbox" name="consent"> Send me this one report. No newsletter, no list.</label>
  <button type="submit" class="btn btn-primary">Email my report</button>
  <p class="prm-msg" role="status" aria-live="polite"></p>
</form>'''


def links(items):
    return "<ul class=\"pr-links\">" + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(t)}</a>{(" <small>" + esc(n) + "</small>") if n else ""}</li>' for t, u, n in items) + "</ul>"


H = "https://immi.homeaffairs.gov.au"
C = "https://www.canada.ca/en/immigration-refugees-citizenship"
AU_PORTALS = [
    ("ImmiAccount: lodge your visa application and see your grant", "https://online.immi.gov.au/lusc/login", ""),
    ("SkillSelect: lodge and update your Expression of Interest", f"{H}/visas/working-in-australia/skillselect", ""),
    ("VEVO: check your visa grant and conditions", f"{H}/visas/already-have-a-visa/check-visa-details-and-conditions/check-conditions-online", ""),
]
AU_REFS = [
    ("Points table for subclass 189, 190 and 491", f"{H}/visas/getting-a-visa/visa-listing/skilled-independent-189/points-table", ""),
    ("Official Home Affairs points calculator", f"{H}/help-support/tools/points-calculator", ""),
    ("SkillSelect invitation rounds and cut-offs", f"{H}/visas/working-in-australia/skillselect/invitation-rounds", ""),
    ("Skilled occupation list (MLTSSL, STSOL, ROL)", f"{H}/visas/working-in-australia/skill-occupation-list", ""),
    ("Skills assessment and assessing authorities", f"{H}/visas/working-in-australia/skills-assessment", ""),
    ("Global visa processing times", f"{H}/visas/getting-a-visa/visa-processing-times/global-visa-processing-times", ""),
    ("Find a registered migration agent (MARA)", "https://www.mara.gov.au/", ""),
]
CA_PORTALS = [
    ("IRCC secure account: create your Express Entry profile and apply", f"{C}/services/application/account.html", ""),
    ("Check your application status", f"{C}/services/application/check-status.html", ""),
    ("Express Entry: how it works", f"{C}/services/immigrate-canada/express-entry.html", ""),
]
CA_REFS = [
    ("CRS criteria (official points grid)", f"{C}/services/immigrate-canada/express-entry/check-score/crs-criteria.html", ""),
    ("2026 changes to Express Entry (3 Nov 2026)", f"{C}/services/immigrate-canada/express-entry/changes.html", ""),
    ("High-wage occupations list", f"{C}/services/immigrate-canada/express-entry/check-score/high-wage.html", ""),
    ("Official CRS tool", "https://www.cic.gc.ca/english/immigrate/skilled/crs-tool.asp", ""),
    ("Express Entry rounds of invitations", f"{C}/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html", ""),
    ("Language test equivalency charts (CLB)", f"{C}/services/immigrate-canada/express-entry/documents/language-requirements/test-equivalency-charts.html", ""),
    ("Provincial Nominee Program", f"{C}/services/immigrate-canada/provincial-nominees.html", ""),
    ("Check processing times", f"{C}/services/application/check-processing-times.html", ""),
    ("Find a licensed immigration consultant (CICC)", "https://college-ic.ca/", ""),
]

AU_STREAMS = [
    ("189 Skilled Independent", "Permanent, points-tested, no sponsor. MLTSSL occupations."),
    ("190 Skilled Nominated", "Permanent, points-tested, state or territory nomination (+5)."),
    ("491 Skilled Work Regional (Provisional)", "5 years, points-tested, state or family nomination (+15). Leads to PR."),
    ("191 Permanent Residence (Skilled Regional)", "PR after 3 years on a 491 or 494 with regional income."),
    ("186 Employer Nomination Scheme", "Permanent, employer sponsored. Direct Entry, Temporary Residence Transition and Labour Agreement streams."),
    ("494 Skilled Employer Sponsored Regional", "5 years, regional employer sponsored. Leads to 191."),
    ("858 National Innovation", "Permanent, for internationally recognised talent. Replaced Global Talent in December 2024."),
    ("Family and partner visas", "Partner (820/801, 309/100) and parent visas. Not points-tested."),
]
CA_STREAMS = [
    ("Federal Skilled Worker (FSW)", "Express Entry. Skilled work abroad or in Canada, CLB 7, 67/100 selection grid."),
    ("Canadian Experience Class (CEC)", "Express Entry. 1 year of skilled Canadian work in the last 3 years."),
    ("Federal Skilled Trades (FST)", "Express Entry. Trades with a certificate of qualification or a job offer."),
    ("Provincial Nominee Program (PNP)", "Enhanced streams (+600 CRS) and base streams run by each province."),
    ("Quebec skilled worker selection", "Quebec selects its own skilled workers, then IRCC grants PR."),
    ("Atlantic Immigration Program", "Employer-driven PR for Nova Scotia, New Brunswick, PEI and Newfoundland and Labrador."),
    ("Rural and Francophone community pilots", "Community recommended PR for smaller communities."),
    ("Caregiver pathways, Start-up Visa and family sponsorship", "Program specific rules. Check current intake status on canada.ca."),
]

FAQ = [
    ("How many points do I need for Australian PR in 2026?",
     "The pass mark for subclass 189, 190 and 491 is 65 points. That is the minimum to lodge an Expression of Interest, not the score that gets invited. In the 15 October 2026 round, the first of the 2026-27 program year, Home Affairs invited 20,000 people for subclass 189 across 159 occupations. Trades such as carpenters and electricians were invited from 65 points, while many professional occupations needed 80 or more."),
    ("Which Australian visa subclass should I choose: 189, 190 or 491?",
     "Choose 189 if your occupation is on the MLTSSL and your score is competitive, since it is permanent with no sponsor. Add 190 for 5 extra points if a state nominates your occupation, and you are happy to live there for 2 years. Choose 491 if you need the 15 nomination points or your occupation is only on the Regional Occupation List; it leads to PR through subclass 191 after 3 years."),
    ("Has the Australian points test changed in 2026?",
     "Not yet in law. The Government announced a redesigned points test on 17 September 2026, after confirming the reform in the May 2026 Budget, but no new points table or start date has been published. The current table, which this calculator uses, still applies."),
    ("What changed in Express Entry on 3 November 2026?",
     "IRCC added a Labour Market Integration factor to the CRS. It gives either Canadian work experience points (up to 80, or 70 with a spouse) plus a 20, 40 or 70 point bonus for 12 months in a high-wage occupation, or 50, 70 or 100 points for a job offer in a high-wage occupation, whichever is higher, up to 150. An LMIA is no longer needed for a qualifying job offer."),
    ("What is a good CRS score in December 2026?",
     "It depends on the draw. Reported November 2026 cut-offs were 547 for a STEM round, 401 for a French-language round and 673 for a provincial nominee round. Canadian Experience Class rounds ran roughly 508 to 519 in 2026 before the 3 November changes. Check the official rounds page for the latest numbers."),
    ("What are the 2026 Express Entry categories?",
     "French-language proficiency, health care and social services, STEM, trades and education continue. New for 2026: medical doctors, researchers and senior managers with Canadian work experience, transport occupations, and skilled military recruits with a Canadian Armed Forces job offer. Renewed categories now need at least one year of eligible experience."),
    ("Where do I find the skilled occupation lists?",
     "For Australia, the MLTSSL, STSOL and ROL on the Home Affairs skilled occupation list page decide which points-tested subclasses you can use, and each state publishes its own nomination list. The Core Skills Occupation List applies to employer sponsored visas. For Canada, look up your NOC 2021 code and TEER level, then check the category and high-wage occupation lists on canada.ca."),
    ("Is this calculator official?",
     "No. It follows the published Australian points table and the CRS criteria in force from 3 November 2026, but it is an estimate for planning. Confirm with the official calculators linked on this page, and get advice from a registered migration agent (Australia) or a licensed consultant (Canada) before you lodge."),
]


def build():
    tpl = open(os.path.join(SITE, "salary-calculator.html"), encoding="utf-8").read()
    head = tpl[:tpl.find("</head>")]
    head = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\n?', "", head, flags=re.S)
    head = re.sub(r"<title>.*?</title>", f"<title>{esc(TITLE)}</title>", head, flags=re.S)
    for pat, v in [(r'(<meta name="description" content=")[^"]*', DESC), (r'(<meta property="og:description" content=")[^"]*', DESC),
                   (r'(<meta name="twitter:description" content=")[^"]*', DESC), (r'(<meta property="og:title" content=")[^"]*', TITLE),
                   (r'(<meta name="twitter:title" content=")[^"]*', TITLE), (r'(<meta property="og:url" content=")[^"]*', URL),
                   (r'(<link rel="canonical" href=")[^"]*', URL), (r'(<link rel="alternate" hreflang="[^"]*" href=")[^"]*', URL),
                   (r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', "https://syedcreates.com/img/covers/og/pr-points-calculator.jpg"),
                   (r'(<meta property="og:image:alt" content=")[^"]*', "Australia PR points and Canada CRS calculator")]:
        head = re.sub(pat, lambda m: m.group(1) + esc(v), head)
    head = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', "", head)
    head = re.sub(r"<style>.*?</style>\n?", "", head, flags=re.S)
    head = re.sub(r'<script[^>]*salary[^>]*></script>\n?', "", head)
    head = re.sub(r'<link[^>]*salary[^>]*>\n?', "", head)
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "isPartOf": {"@id": "https://syedcreates.com/#website"},
         "inLanguage": "en", "datePublished": TODAY, "dateModified": TODAY, "breadcrumb": {"@id": URL + "#breadcrumb"},
         "about": [{"@type": "Thing", "name": "Australian skilled migration points test"}, {"@type": "Thing", "name": "Canada Express Entry Comprehensive Ranking System"}]},
        {"@type": "WebApplication", "@id": URL + "#australia", "name": "Australia PR points calculator (subclass 189, 190, 491)", "url": URL + "#australia",
         "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "description": "Calculates SkillSelect points for subclass 189, 190 and 491, recommends a subclass and emails the report."},
        {"@type": "WebApplication", "@id": URL + "#canada", "name": "Canada CRS calculator (Express Entry, November 2026 rules)", "url": URL + "#canada",
         "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "description": "Calculates the Comprehensive Ranking System score including the Labour Market Integration factor, checks FSW, CEC and FST eligibility and emails the report."},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://syedcreates.com/calculator"},
            {"@type": "ListItem", "position": 3, "name": "PR points calculator", "item": URL}]},
        *video_schema(),
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]}
    head += ('<link rel="stylesheet" href="/assets/pr-calculator.css?v=20261202a">\n'
             '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False, separators=(",", ":")) + "</script>\n")
    body_open = tpl[tpl.find("</head>"):tpl.find('<header class="page-hero')]
    if body_open.find('<header class="page-hero') == -1 and '<main' in body_open:
        body_open = tpl[tpl.find("</head>"):tpl.find("<main")]
    foot = tpl[tpl.find('<footer class="site-foot">'):]
    foot = re.sub(r'<script[^>]*salary-calculator[^>]*></script>\n?', "", foot)
    foot = re.sub(r'<script[^>]*(jspdf|html2canvas|quotes)[^>]*></script>\n?', "", foot)
    foot = foot.replace("</body>", '<script src="/assets/pr-calculator.js?v=20261202a" defer></script>\n</body>')

    faq_html = "".join(f'<details class="pr-faq"><summary><h3>{esc(q)}</h3></summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    streams = lambda items: '<ul class="pr-streams">' + "".join(f"<li><b>{esc(n)}</b><span>{esc(d)}</span></li>" for n, d in items) + "</ul>"
    main = f'''<header class="page-hero pr-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/calculator">Calculators</a> / PR points</div>
    <div class="pr-kick"><span class="pr-chip">Updated 1 Dec 2026</span><span>Canada CRS rules from 3 Nov 2026</span><span>Free emailed report</span></div>
    <h1 class="display">Australia PR points and <span class="tg1">Canada CRS calculator</span></h1>
    <p>Answer a few questions and get your score, the visa subclass or Express Entry stream that fits you best, the fastest ways to add points, and a report in your inbox. Built on the official Australian points table and the Canadian CRS criteria.</p>
    <div class="pr-pick" role="tablist" aria-label="Choose a country">
      <button type="button" role="tab" class="pr-tab" data-pr-tab="australia" aria-controls="pr-au" aria-selected="true">{FLAG_AU}<span><b>Australia PR points</b><small>Subclass 189, 190, 491</small></span></button>
      <button type="button" role="tab" class="pr-tab" data-pr-tab="canada" aria-controls="pr-ca" aria-selected="false">{FLAG_CA}<span><b>Canada CRS score</b><small>Express Entry, Nov 2026 rules</small></span></button>
    </div>
    <p class="pr-canada-link"><a href="/canada">{FLAG_CA}<span><b>Moving to Canada for IT?</b> Explore the Canada map, tech cities, careers, pros and cons<i aria-hidden="true"> &rarr;</i></span></a></p>
  </div>
</header>
<main id="main">
<section class="bx-sec pr-calc-sec" id="calculators"><div class="wrap">
  <div class="pr-panel" id="pr-au" role="tabpanel" data-pr-panel="australia">
    <div class="pr-panel-h"><h2 id="australia" class="display">{FLAG_AU} How many Australian PR points do you have?</h2><p>The SkillSelect points test for the Skilled Independent (189), Skilled Nominated (190) and Skilled Work Regional (491) visas. Pass mark 65.</p></div>
    <div class="pr-grid">{AU_FORM}<aside class="pr-res"><div id="au-result" aria-live="polite"></div>{mailbox("australia","Australia PR")}</aside></div>
  </div>
  <div class="pr-panel" id="pr-ca" role="tabpanel" data-pr-panel="canada" hidden>
    <div class="pr-panel-h"><h2 id="canada" class="display">{FLAG_CA} What is your Canada CRS score?</h2><p>The Express Entry Comprehensive Ranking System with the Labour Market Integration factor that started on 3 November 2026. Out of 1,200.</p></div>
    <div class="pr-grid">{CA_FORM}<aside class="pr-res"><div id="ca-result" aria-live="polite"></div>{mailbox("canada","Canada CRS")}</aside></div>
  </div>
  <p class="pr-disc">An estimate for planning, not migration advice. Rules and cut-offs change often. Check the official pages below, and speak to a registered migration agent (Australia) or a licensed immigration consultant (Canada) before you lodge.</p>
</div></section>

<section class="bx-sec pr-videos" id="videos" aria-labelledby="vid-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Watch before you apply</span><h2 id="vid-t" class="display">Short videos that explain <span class="t1">the process</span></h2><p class="lede">Official IRCC and test-maker videos where they exist, plus recent explainers on the Australian points table. Videos load only when you press play.</p></div>
  {vrow("australia", FLAG_AU, "Australia: points table and the latest invitation round")}
  {vrow("canada", FLAG_CA, "Canada: Express Entry, CRS and category rounds")}
  {vrow("tests", '<span class="pr-vtag">EN / FR</span>', "Language tests: PTE Core and TEF Canada")}
  <p class="pr-vmore reveal">Preparing for the test itself? Read the <a href="/pte-tef-preparation-guide">PTE Academic, PTE Core and TEF Canada preparation guide</a>.</p>
</div></section>

<section class="bx-sec pr-news" aria-labelledby="news-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">What changed in 2026</span><h2 id="news-t" class="display">What is new for PR applicants <span class="t1">this year?</span></h2></div>
  <div class="pr-news-grid">
    <article class="reveal">{FLAG_AU}<h3>Australia: points test redesign announced, not yet law</h3><p>The May 2026 Budget confirmed a reform of the points test toward younger, higher-skilled migrants with stronger English, and a redesigned test was announced on 17 September 2026. No new table or start date is published, so the current table still applies. Ministerial Directions 121 and 122 have set processing priorities for skilled visas since 19 September 2026.</p></article>
    <article class="reveal">{FLAG_CA}<h3>Canada: Labour Market Integration factor from 3 November 2026</h3><p>Canadian work experience now earns up to 80 points (70 with a spouse) plus a 20, 40 or 70 point high-wage bonus, or a high-wage job offer earns 50, 70 or 100, whichever is higher, up to 150. Job offers no longer need an LMIA. Skill transferability is unchanged.</p></article>
    <article class="reveal">{FLAG_CA}<h3>Canada: ten Express Entry categories for 2026</h3><p>French, health care and social services, STEM, trades and education continue, now needing one year of experience. New: medical doctors, researchers and senior managers with Canadian work experience, transport occupations, and skilled military recruits.</p></article>
  </div>
</div></section>

<section class="bx-sec pr-resources" id="resources" aria-labelledby="res-t"><div class="wrap">
  <div class="sec-head reveal"><span class="eyebrow">Resources</span><h2 id="res-t" class="display">Where do you apply, and which <span class="t1">official pages</span> matter?</h2><p>Only government sources and the official regulators. Bookmark these before you lodge anything.</p></div>
  <div class="pr-res-grid">
    <div class="pr-res-col reveal">
      <h3>{FLAG_AU} Australia</h3>
      <h4>Apply and check your grant</h4>{links(AU_PORTALS)}
      <h4>Official references</h4>{links(AU_REFS)}
      <h4>Permanent residence pathways</h4>{streams(AU_STREAMS)}
      <h4>Skilled occupation lists</h4>
      <ul class="pr-streams">
        <li><b>MLTSSL</b><span>Medium and Long-term Strategic Skills List. Open to 189, 190 and 491.</span></li>
        <li><b>STSOL</b><span>Short-term Skilled Occupation List. 190 and 491, not 189.</span></li>
        <li><b>ROL</b><span>Regional Occupation List. 491 only.</span></li>
        <li><b>CSOL</b><span>Core Skills Occupation List, used for employer sponsored visas (482 Skills in Demand Core Skills stream and 186 Direct Entry) since 7 December 2024.</span></li>
        <li><b>State nomination lists</b><span>Each state and territory publishes its own 190 and 491 list every program year.</span></li>
      </ul>
    </div>
    <div class="pr-res-col reveal">
      <h3>{FLAG_CA} Canada</h3>
      <h4>Apply and check your status</h4>{links(CA_PORTALS)}
      <h4>Official references</h4>{links(CA_REFS)}
      <h4>Permanent residence pathways</h4>{streams(CA_STREAMS)}
      <h4>Occupation lists</h4>
      <ul class="pr-streams">
        <li><b>NOC 2021 and TEER</b><span>Find your 5 digit NOC code. Express Entry skilled work means TEER 0, 1, 2 or 3.</span></li>
        <li><b>High-wage occupations</b><span>NOC codes whose median wage is at least 1.3 times the average. Needed for the new job offer and high-wage bonus points.</span></li>
        <li><b>Category-based selection lists</b><span>Eligible NOC codes for each of the ten 2026 categories, published by IRCC.</span></li>
        <li><b>Provincial in-demand lists</b><span>Each province publishes the occupations its PNP streams target.</span></li>
      </ul>
    </div>
  </div>
</div></section>

<section class="bx-sec" aria-labelledby="faq-t"><div class="wrap pr-faq-wrap">
  <div class="sec-head reveal"><span class="eyebrow">FAQ</span><h2 id="faq-t" class="display">Questions people ask about <span class="t2">PR points</span></h2></div>
  {faq_html}
</div></section>

<section class="bx-sec"><div class="wrap"><div class="pt-cta reveal"><b>Moving for a job, not just a visa?</b><p>A strong offer can shape your visa route. I help people sharpen their positioning, interviews and salary story for roles abroad.</p><div class="bx-ctas" style="justify-content:flex-start"><a class="btn btn-primary" data-track="schedule_click" href="/schedule-meeting">Schedule meeting</a><a class="btn btn-ghost" href="/interview-prep">Interview prep</a><a class="btn btn-ghost" href="/salary-calculator">Salary growth calculator</a></div></div></div></section>
</main>
'''
    out = head + body_open + main + foot
    open(os.path.join(SITE, "pr-points-calculator.html"), "w", encoding="utf-8").write(out)
    print("built", len(out))


if __name__ == "__main__":
    build()
