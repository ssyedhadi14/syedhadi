"""Builds the Resources section of /ielts (videos, band 9 tips, smart tricks, action plan per skill)
and injects it into build/ielts_main.html between the RESOURCES markers.

Videos were checked through YouTube oEmbed on 8 Dec 2026. Re-check before adding new ones.
Run: python3 build/ielts_resources.py && python3 build/ielts_page.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN = ROOT / "build" / "ielts_main.html"

SKILLS = [
  {
    "id": "listening", "name": "Listening", "meta": "30 min, 40 questions, 4 parts",
    "intro": "Band 9 needs 39 or 40 correct. Nearly every lost mark is a spelling slip, a missed plural or a distractor, so train accuracy, not just understanding.",
    "videos": [
      ("tU7VNrgCJdU", "15 Listening Tips & Tricks for IELTS Band 9", "E2 IELTS"),
      ("jWxeXGyP7-g", "IELTS Listening Practice: What You NEED to Know", "IELTS Advantage"),
      ("q7xCHfDRdug", "The ONLY IELTS Listening Course You Need", "IELTS Advantage"),
      ("DhgxUk9gWxI", "IELTS Listening Tips and Tricks: How I got a band 9", "Fastrack IELTS"),
      ("SYHWCn0GqCw", "How Do I Get Band 9 in IELTS Listening?", "IELTS Advantage"),
      ("6WzzD-qGN2k", "I Got Band 9 in 3 Weeks: IELTS Listening tips", "Rachel Joy"),
    ],
    "tips": [
      "Use every pause to read ahead. Underline the key word in each question and predict the answer type: a number, a name, a noun, a plural.",
      "Answers come in question order. If you miss one, let it go at once and lock onto the next question, or you lose two.",
      "Expect the speaker to correct themselves. \"Tuesday, sorry, Thursday\" is a planned trap; the last version is the answer.",
      "Follow the word limit exactly. \"NO MORE THAN TWO WORDS\" means a three word answer is wrong even if it is correct English.",
      "Spelling counts. Learn the alphabet sounds cold, especially A, E, I, G, J, H, W and Y, plus \"double\" letters.",
      "In Part 4 the paraphrase is your signpost: you hear the idea in different words, and the answer follows shortly after.",
    ],
    "hacks": [
      "Check grammar fit: if the gap follows \"a\", the answer is singular; if it follows \"several\", it is plural.",
      "\"Oh\" means zero in phone numbers, and \"double five\" means 55. Practise writing numbers as you hear them.",
      "On paper, write in pencil in CAPITAL LETTERS when you transfer. Capitals hide messy handwriting and are accepted.",
      "Map questions: find the start point on the map before the audio begins and trace the route with your pen as you listen.",
      "Multiple choice: every option is usually mentioned. Listen for the one that is confirmed, not the one that is said first.",
    ],
    "plan": [
      ("Day 1", "Learn the format and the spelling traps.", [("Lesson: Part 1 forms", "L:l1"), ("Drill: spelling and numbers", "D:dictation")]),
      ("Days 2 to 3", "Distractors and multiple choice, then the lecture part.", [("Lesson: Parts 2 and 3", "L:l2"), ("Lesson: Part 4", "L:l3")]),
      ("Day 4", "Sit a full timed Listening test, then review every wrong answer and write why you missed it.", [("Listening mock test", "T:listening")]),
      ("Every day after", "20 minutes of English audio (podcast or news) with transcript: listen once, then read along and note new paraphrases.", []),
    ],
  },
  {
    "id": "reading", "name": "Reading", "meta": "60 min, 40 questions, 3 sections",
    "intro": "General Training Reading needs about 40 out of 40 for band 9, so time control matters as much as English. Aim to finish with 5 minutes spare to check.",
    "videos": [
      ("KadZ3KYzM0I", "15 Reading Tips for IELTS Academic & IELTS General", "E2 IELTS"),
      ("MytFO2fFiXY", "Reading IELTS Tips and Tricks (Academic & General Training)", "Complete Test Success"),
      ("cNA8KkttaEY", "IELTS Reading Tips and Common Questions", "Fastrack IELTS"),
      ("apOCnYpR-9g", "This Band 9 IELTS Reading Strategy Changes Everything", "IELTS Advantage"),
      ("OtmUQwPVLko", "The Only IELTS Reading Course You Need", "IELTS Advantage"),
      ("eWwbUhQCzMc", "IELTS Reading: 12 Tips and Tricks to Score 9 Bands", "Yash Mittra, YMGrad"),
    ],
    "tips": [
      "Split your hour: about 15 minutes for Section 1, 20 for Section 2 and 25 for Section 3, the longest text.",
      "Read the questions first, then scan for names, numbers and capital letters to find the right paragraph fast.",
      "Expect synonyms, not copies. The text says \"staff\" where the question says \"employees\". Build a paraphrase list.",
      "TRUE means the text says the same thing; FALSE means it says the opposite; NOT GIVEN means it says nothing about it.",
      "Most question types follow text order. Headings and matching do not, so do them after the in-order questions.",
      "Copy words exactly from the text for gap fills, spelled as they appear, within the word limit.",
    ],
    "hacks": [
      "Answer every question. There is no penalty for a wrong answer, so never leave a blank.",
      "For headings, read the first and last sentence of each paragraph first. Cross out headings as you use them.",
      "If a NOT GIVEN question is eating time, move on. Spending 4 minutes on one mark costs you easier marks later.",
      "Watch qualifiers: \"all\", \"some\", \"always\", \"only\" and \"never\" are where TRUE turns into FALSE.",
      "On the computer test, use the highlight tool on key words so you can find your place again quickly.",
    ],
    "plan": [
      ("Day 1", "Scanning practice on short everyday and workplace texts.", [("Lesson: Sections 1 and 2", "L:r1")]),
      ("Day 2", "Master the hardest question type.", [("Lesson: TRUE, FALSE, NOT GIVEN", "L:r2"), ("Drill: TFNG", "D:tfng")]),
      ("Day 3", "Headings, summaries and the timing plan.", [("Lesson: Section 3", "L:r3")]),
      ("Day 4", "Sit a full 60 minute Reading test, then sort every mistake by type: vocabulary, paraphrase, or time.", [("Reading mock test", "T:reading")]),
      ("Every day after", "Read one news article or work notice and list 5 paraphrase pairs you notice.", []),
    ],
  },
  {
    "id": "writing", "name": "Writing", "meta": "60 min, a letter and an essay",
    "intro": "Writing is marked on 4 equal criteria: task achievement, coherence, vocabulary and grammar. Band 9 is about doing all four well, not about long or fancy words.",
    "videos": [
      ("rk4BWIo0Hec", "IELTS Writing Task 1 General Training: Formal vs Informal Letters", "IELTS Advantage"),
      ("XjWZozpvyKk", "IELTS Writing Task 1: Start Your Letter the Right Way", "IELTS Advantage"),
      ("EOBD9iNjeCU", "7 Things My Band 7+ IELTS Writing Students Have In Common", "IELTS Advantage"),
      ("NgfuqjTK-Ws", "The Most Common Reason People Fail IELTS Writing", "IELTS Advantage"),
      ("5o_oph2vhGM", "Band 9 IELTS Writing Sample: Exam Tips and Tricks", "E2 IELTS"),
      ("zdZ_pq6Uy0o", "How to Write a Band 9 Essay (Task 2)", "TED-IELTS"),
      ("eE-K6Jg1a4E", "IELTS Writing Task 2 Band 9 Sample Essay", "IELTS with Ralph"),
    ],
    "tips": [
      "Do Task 2 first if you tend to run out of time. It is worth twice as many marks as Task 1.",
      "Letter: cover all 3 bullet points fully, and pick one tone (formal, semi-formal or informal) and keep it all the way through.",
      "Essay: answer the exact question in your introduction, give a clear position, and keep that position to the end.",
      "One main idea per body paragraph, explained and supported with a specific example.",
      "Write at least 150 words for the letter and 250 for the essay. Under length loses marks; 10 to 15% over is plenty.",
      "Leave 3 minutes to proofread for articles, plurals, subject-verb agreement and tense.",
    ],
    "hacks": [
      "Plan for 5 minutes before writing. A clear plan is the fastest way to a higher coherence score.",
      "Use linking words accurately rather than often. \"However\" and \"For example\" used well beat \"Moreover\" in every sentence.",
      "Paraphrase the prompt in your first line instead of copying it. Copied words are not counted.",
      "Learn 2 or 3 opening and closing lines per tone so the letter starts and ends without thinking.",
      "Avoid memorised paragraphs. Examiners spot them and they do not answer the specific question.",
    ],
    "plan": [
      ("Day 1", "The letter structure and the right tone.", [("Lesson: Task 1 letter", "L:w1"), ("Drill: letter tone", "D:tone")]),
      ("Day 2", "Openings, closings and phrases you can reuse.", [("Lesson: openings and closings", "L:w2")]),
      ("Day 3", "The essay structure, then how marking works.", [("Lesson: Task 2 essay", "L:w3"), ("Lesson: how writing is marked", "L:w4")]),
      ("Day 4", "Write both tasks under time, then read your AI marking: criterion bands, corrections and the model answers.", [("Writing mock test", "T:writing")]),
      ("Every day after", "Write one essay introduction and one letter opening in 10 minutes, and fix 3 grammar points.", []),
    ],
  },
  {
    "id": "speaking", "name": "Speaking", "meta": "11 to 14 min, 3 parts",
    "intro": "Speaking is marked on fluency, vocabulary, grammar and pronunciation. Band 9 sounds natural and relaxed, so practise talking, not memorising.",
    "videos": [
      ("TnPsrlxITmI", "Don't Make THIS Mistake in IELTS Speaking", "IELTS Advantage"),
      ("EbfM8XClyoU", "IELTS Speaking Part 2 Strategy", "IELTS Advantage"),
      ("WVkeEFs1hUo", "Band 9 IELTS Speaking test sample: Part 3", "IELTS by IDP"),
      ("9gWxx1ntHTs", "IELTS Speaking Band 9 Sample Test", "Oxford Online English"),
      ("gfKS-p7thDU", "Band 9.0 IELTS Practice Speaking Exam", "IELTS Advantage"),
      ("RPwsAmKlY0Y", "IELTS Speaking Band 9 Computer-based Mock Exam", "GeneralEnglishHelp"),
    ],
    "tips": [
      "Part 1: answer, then add one reason or example. Two or three sentences is ideal; one word is too short.",
      "Part 2: use the full minute to plan key words for each prompt, then keep talking until the examiner stops you.",
      "Part 3: give an opinion, explain why, and compare or look at another side. This is where band 8 and 9 are decided.",
      "Self-correct naturally if you make a slip. It shows control and does not lose marks.",
      "Use some less common words and idioms only when they fit. Accuracy beats showing off.",
      "Speak at a steady pace with clear word stress. Clarity matters far more than accent.",
    ],
    "hacks": [
      "Buy thinking time with natural phrases: \"That's an interesting question, I haven't thought about it much, but...\"",
      "If you do not understand, ask: \"Could you repeat the question, please?\" It costs nothing.",
      "For Part 2, a simple frame keeps you going: what, when, where, who with, and why it matters to you.",
      "Record yourself on the speaking mock test and listen back for fillers like \"umm\" and repeated words.",
      "Mix tenses on purpose: past for stories, present perfect for experience, conditionals for hypotheticals.",
    ],
    "plan": [
      ("Day 1", "Short answers done well.", [("Lesson: Part 1", "L:s1")]),
      ("Day 2", "The long turn, with a 1 minute plan.", [("Lesson: Part 2", "L:s2")]),
      ("Day 3", "Discussion, opinions and comparisons.", [("Lesson: Part 3", "L:s3"), ("Drill: collocations", "D:vocab")]),
      ("Day 4", "Do the full speaking test, read your AI feedback and transcript, and note 3 things to fix.", [("Speaking mock test", "T:speaking")]),
      ("Every day after", "Talk for 2 minutes on a random topic card and record it. Compare with yesterday's recording.", []),
    ],
  },
]

e = html.escape


def video(vid, title, channel):
    return (f'<button type="button" class="ix-yt" data-yt="{vid}" aria-label="Play video: {e(title)} by {e(channel)}">'
            f'<span class="ix-yt-media"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">'
            f'<span class="ix-yt-play" aria-hidden="true"></span></span>'
            f'<span class="ix-yt-t">{e(title)}</span><span class="ix-yt-c">{e(channel)}</span></button>')


def panel(s, first):
    vids = "".join(video(*v) for v in s["videos"])
    tips = "".join(f"<li>{e(t)}</li>" for t in s["tips"])
    hacks = "".join(f"<li>{e(t)}</li>" for t in s["hacks"])
    steps = []
    for day, text, acts in s["plan"]:
        btns = "".join(f'<button type="button" class="ix-act" data-act="{a}">{e(l)}</button>' for l, a in acts)
        steps.append(f'<li><span class="ix-res-day">{e(day)}</span><div><p>{e(text)}</p>{"<div class=ix-res-acts>" + btns + "</div>" if btns else ""}</div></li>')
    hidden = "" if first else " hidden"
    return f'''
      <div class="ix-res-panel" id="res-{s["id"]}" role="tabpanel" aria-labelledby="res-tab-{s["id"]}"{hidden}>
        <p class="ix-res-intro"><span class="ix-tag">{e(s["meta"])}</span> {e(s["intro"])}</p>
        <a class="ix-cheat" href="/downloads/ielts/ielts-{s["id"]}-cheat-sheet.pdf" download data-track="ielts_cheatsheet_{s["id"]}"><span class="ix-cheat-ic" aria-hidden="true">PDF</span><span><b>{e(s["name"])} cheat sheet</b><small>One page: format, band scores, band 9 tips, traps and a 7 day plan</small></span><span class="ix-cheat-dl">Download</span></a>
        <h3>Watch</h3>
        <div class="ix-yt-grid">{vids}</div>
        <div class="ix-res-cols">
          <div class="ix-res-box"><h3>Band 9 tips</h3><ul class="ix-res-list">{tips}</ul></div>
          <div class="ix-res-box"><h3>Smart tricks</h3><ul class="ix-res-list ix-res-hacks">{hacks}</ul></div>
        </div>
        <div class="ix-res-box ix-res-plan"><h3>{e(s["name"])} action plan</h3><ol>{"".join(steps)}</ol></div>
      </div>'''


def build():
    tabs = "".join(
        f'<button type="button" role="tab" id="res-tab-{s["id"]}" aria-controls="res-{s["id"]}" aria-selected="{"true" if i == 0 else "false"}" data-res="{s["id"]}">{e(s["name"])}</button>'
        for i, s in enumerate(SKILLS))
    panels = "".join(panel(s, i == 0) for i, s in enumerate(SKILLS))
    return f'''<!-- RESOURCES:START -->
<section class="bx-sec ix-sec" id="resources">
  <div class="wrap">
    <div class="ix-sec-h"><p class="eyebrow">Resources</p><h2>Cheat sheets, videos, band 9 tips and an action plan for each skill</h2><p>Pick a skill. Each one has a one page PDF cheat sheet, the most watched band 9 videos, the tips that matter most at band 8 and 9, a few smart tricks, and a short action plan that links straight to the lessons, drills and tests on this page.</p></div>
    <div class="ix-res-tabs" role="tablist" aria-label="Choose a skill">{tabs}</div>{panels}
    <p class="ix-note">Videos are from independent IELTS teachers and IDP, shown with their channel name and played from YouTube only when you press play. No trick replaces practice: the fastest route to a higher band is timed tests plus careful review.</p>
  </div>
</section>
<!-- RESOURCES:END -->'''


def main():
    src = MAIN.read_text()
    block = build()
    if "<!-- RESOURCES:START -->" in src:
        src = re.sub(r"<!-- RESOURCES:START -->.*?<!-- RESOURCES:END -->", lambda m: block, src, flags=re.S)
    else:
        anchor = '<section class="bx-sec ix-sec" id="practice">'
        assert anchor in src
        src = src.replace(anchor, block + "\n\n" + anchor, 1)
    tab_old = '<a href="#practice">Practice</a>'
    if '<a href="#resources">' not in src:
        assert tab_old in src
        src = src.replace(tab_old, '<a href="#resources">Resources</a>' + tab_old, 1)
    assert "—" not in block
    MAIN.write_text(src)
    print("resources injected:", sum(len(s["videos"]) for s in SKILLS), "videos")


if __name__ == "__main__":
    main()
