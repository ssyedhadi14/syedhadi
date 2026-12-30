#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-11
Purpose: Builds site/shia-laws.html, a plain English reading guide to Ayatollah Sistani's "Islamic Laws"
         (4th edition, 2023). The official PDF is embedded from sistani.org (not copied to this site), with a
         chapter map, a glossary of key terms, a start here path, FAQ and sources. The chapter notes describe
         what each chapter covers; they are not rulings. Head, nav and footer are reused from
         site/pr-points-calculator.html so the shell matches the rest of the site.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/shia_laws_page.py && python3 build/llms_build.py && python3 build/feed_build.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
URL = "https://syedcreates.com/shia-laws"
PDF = "https://www.sistani.org/files-new/book-pdf/english-islamic-laws-2023.pdf"
QA = "https://www.sistani.org/english/qa/"
ASK = "https://www.sistani.org/english/send-question/"
DATE = "2026-12-11"
DATE_H = "11 Dec 2026"
V = "20261211c"
TITLE = "Shia Islamic Laws by Sistani: Read Online, Made Simple"
DESC = ("Read Ayatollah Sistani's Islamic Laws (4th edition, 2023) online or as a PDF, with a plain English "
        "chapter map, key terms explained and common questions.")
H1 = "Shia Islamic laws, made simple"
LEDE = ("Read Ayatollah Sistani's Islamic Laws, the English book of his rulings (4th edition, 2023), right here "
        "or as a PDF. Then use the plain English chapter map and the key terms below to find what you need "
        "in minutes. This page is a reading guide, not a source of rulings: the book and the office of "
        "Ayatollah Sistani are the reference.")
OG_IMG = "https://syedcreates.com/img/covers/og/shia-laws.jpg"


def esc(s):
    return html.escape(s, quote=True)


# (number, English name, Arabic term or "", book page, plain summary)
GROUPS = [
    ("Start here", "Who you follow and why. Read this chapter before any other.", [
        (1, "Following a Jurist", "Taqlid", 1, "Why a Muslim who is not a jurist follows a qualified one, how to choose the most learned, and what to do when a ruling is a precaution."),
    ]),
    ("Worship and daily practice", "Cleanliness, prayer, fasting and retreat: the chapters most people open every week.", [
        (2, "Purification", "Taharah", 11, "Which things are impure, how to clean them, and how to perform wudu, ghusl and tayammum. Also covers preparing and burying the deceased."),
        (3, "Prayer", "Salah", 179, "Daily prayers, their times, the qibla, clothing and place, each part of the prayer, mistakes and doubts, make up prayers and prayer while travelling."),
        (4, "Fasting", "Sawm", 367, "Who must fast, what breaks a fast, making up missed fasts, atonement, fasting while travelling and sighting the new moon."),
        (5, "Spiritual Retreat", "I'tikaf", 409, "Staying in a mosque for worship for at least three days while fasting, and the conditions that make the retreat valid."),
    ]),
    ("Money duties", "The yearly payments on wealth and income.", [
        (6, "The One Fifth Tax", "Khums", 423, "The one fifth due each year on savings left after expenses and on a few other items, and how it is split into Sahm e Imam and Sahm e Sadat."),
        (8, "Alms Tax", "Zakat", 453, "The alms due on specific wealth such as gold and silver coins, livestock and certain crops, plus Zakat al Fitrah at the end of Ramadan."),
        (7, "Enjoining Good and Forbidding Evil", "", 447, "When a Muslim should encourage what is right and discourage what is wrong, and the conditions and stages for doing it."),
        (9, "Hajj", "", 491, "A short chapter on when the pilgrimage to Makkah becomes obligatory."),
    ]),
    ("Business, work and contracts", "Buying, selling, renting, lending and doing business with others.", [
        (10, "Buying and Selling", "", 497, "What makes a sale valid, what may not be sold, interest, and the options to cancel a deal."),
        (11, "Partnership", "Shirkah", 525, "Owning or running something together and sharing its profit."),
        (12, "Settlement", "Sulh", 533, "Agreeing to settle a claim or give something on mutually agreed terms."),
        (13, "Hiring and Renting", "Ijarah", 539, "Renting property or hiring someone's work, and the duties of both sides."),
        (14, "Sleeping Partnership", "Mudarabah", 551, "One person gives the capital, the other trades with it, and the profit is shared."),
        (15, "Reward", "Ju'alah", 557, "Promising a reward to whoever completes a task, such as finding something lost."),
        (16, "Sharecropping", "Muzara'ah", 561, "A landowner and a farmer agree to share the crop."),
        (17, "Tree Tending and Tree Planting", "Musaqah, Mugharasah", 567, "Looking after or planting trees in return for a share of the fruit or the trees."),
        (18, "Those Who Cannot Manage Their Property", "", 573, "Who is not allowed to decide on their own property, and why."),
        (19, "Agency", "Wikalah", 577, "Appointing someone to act on your behalf."),
        (20, "Loan", "Qard", 583, "Lending and borrowing money, repaying it, and why a condition of extra payment is not allowed."),
        (21, "Transfer of Debt", "Hawalah", 589, "Moving a debt so that someone else pays it."),
        (22, "Security", "Rahn", 593, "Giving property as security for a debt."),
        (23, "Suretyship", "Daman", 597, "Taking on responsibility for someone else's debt."),
        (24, "Surety for a Debtor's Appearance", "Kafalah", 603, "Guaranteeing that a debtor will appear when called."),
        (25, "Deposit and Trust", "Wadi'ah, Amanah", 607, "Keeping someone's property safe for them, and what happens if it is lost."),
        (26, "Lending Things for Use", "'Ariyah", 613, "Letting someone use an item free of charge."),
    ]),
    ("Family", "Marriage, nursing and divorce.", [
        (27, "Marriage", "Nikah", 619, "How a marriage contract is made, who may marry whom, the mahr, and the rights of husband and wife."),
        (28, "Breastfeeding", "Rida'", 647, "How nursing a child creates family ties that affect who may marry whom."),
        (29, "Divorce", "Talaq", 659, "How a divorce is carried out, its conditions and the waiting period that follows."),
    ]),
    ("Property, food and promises", "Lost and taken property, what we eat, and the promises we make to God.", [
        (30, "Usurpation", "Ghasb", 675, "Taking or using someone's property without right, and the duty to return it."),
        (31, "Found Property", "Luqatah", 681, "What to do when you find something someone has lost."),
        (32, "Slaughtering and Hunting", "", 687, "How animals must be slaughtered or hunted for their meat to be halal."),
        (33, "Eating and Drinking", "", 703, "Which foods and drinks are halal and which are forbidden, with recommended manners."),
        (34, "Vow and Covenant", "Nadhr, 'Ahd", 711, "Promising God to do or leave something, and what follows if you break it."),
        (35, "Oath", "Qasam", 721, "Swearing by God, when an oath is binding and what follows if you break it."),
    ]),
    ("Endowment, wills and inheritance", "Giving for good causes and passing on what you own.", [
        (36, "Charitable Endowment", "Waqf", 727, "Setting property aside permanently for a good cause."),
        (37, "Will", "Wasiyyah", 735, "Writing a will, what it may cover and how much of the estate it can direct."),
        (38, "Inheritance", "Irth", 747, "Who inherits from whom and in what shares."),
    ]),
]
BACK = [("Glossary", 765), ("Table of weights, measures and values", 777),
        ("Biography of Ayatollah Sistani", 779), ("List of updated rulings", 787)]

SCALE = [
    ("Wajib", "Obligatory", "You must do it. Leaving it is a sin.", "sl-s1"),
    ("Mustahab", "Recommended", "Doing it earns reward. Leaving it is no sin.", "sl-s2"),
    ("Mubah", "Permissible", "Neither rewarded nor punished. Your choice.", "sl-s3"),
    ("Makruh", "Disliked", "Better to avoid. Doing it is not a sin.", "sl-s4"),
    ("Haram", "Forbidden", "You must avoid it. Doing it is a sin.", "sl-s5"),
]

TERMS = [
    ("Marja'", "source of emulation", "A senior jurist whose rulings people follow in practical matters. Ayatollah Sistani is a marja'."),
    ("Mujtahid", "qualified jurist", "Someone able to derive rulings directly from the sources of Islamic law."),
    ("Taqlid", "following", "Acting on the rulings of a qualified jurist in practical matters when you are not one yourself."),
    ("Fatwa", "ruling", "A jurist's firm answer on a point of law."),
    ("Obligatory precaution", "al ihtiyat al wajib", "The jurist has not given a firm fatwa on this point. You either act on the precaution or follow another qualified jurist's fatwa on it, as chapter 1 explains."),
    ("Recommended precaution", "al ihtiyat al mustahab", "There is a firm fatwa, and the precaution is extra care you may choose to take."),
    ("Najis", "impure", "Ritually impure. Najis things make what they touch impure under the rules in chapter 2."),
    ("Tahir", "pure", "Ritually pure."),
    ("Wudu", "ablution", "Washing the face and arms and wiping the head and feet before prayer."),
    ("Ghusl", "ritual bath", "Washing the whole body in a set way, required in certain situations."),
    ("Tayammum", "dry ablution", "Used in place of wudu or ghusl when water cannot be used."),
    ("Niyyah", "intention", "Doing an act of worship to obey God."),
    ("Qada", "making up", "Performing a missed prayer or fast later."),
    ("Kaffarah", "atonement", "A set compensation, such as feeding the poor or fasting, for certain broken obligations."),
    ("Mahr", "marriage gift", "What the husband gives the wife as part of the marriage contract."),
    ("'Iddah", "waiting period", "The time a woman waits after divorce or her husband's death before she may remarry."),
    ("Khums", "one fifth", "The yearly payment of one fifth on savings left after expenses and on some other items."),
    ("Sahm e Imam, Sahm e Sadat", "the two halves of khums", "Khums is split into the share of the Imam and the share for needy descendants of the Prophet."),
]

FAQ = [
    ("Is this the official Islamic Laws book of Ayatollah Sistani?",
     "Yes. The viewer shows the fourth edition (2023) of Islamic Laws according to the fatwas of Ayatollah Sistani, translated and annotated by Mohammed Ali Ismail and published by the World Federation of KSIMC. The PDF loads straight from the official sistani.org website. This site does not host or change a copy."),
    ("Where should I start if I am new to this book?",
     "Start with chapter 1, Following a Jurist (Taqlid), because it explains who you follow and how to read the precautions. Then read Purification and Prayer, which you use every day. Keep the key terms section of this page open while you read, and use the book's own glossary on page 765."),
    ("What does obligatory precaution mean in the book?",
     "It means Ayatollah Sistani has not given a firm fatwa on that point. A follower may act on the precaution, or follow the fatwa of another qualified jurist on that one issue. Chapter 1 of the book explains exactly how this works, so read it before relying on any precaution."),
    ("Can I download the Islamic Laws PDF?",
     "Yes. Use the Download button above the viewer to save the full book from sistani.org, or Open in new tab to read it in your browser's own PDF reader. On a phone, the Google viewer inside this page is usually the easiest way to read without downloading the whole file."),
    ("What if my question is not answered in the book?",
     "Search the official questions and answers on sistani.org, which are grouped by topic from A to Z. If you still cannot find it, use the Send Question form on the same site or ask a representative of Ayatollah Sistani or a trusted local scholar. Do not rely on this page for a ruling."),
    ("Does this page give religious rulings?",
     "No. The chapter notes and key terms here are plain English explanations to help you find your way around the book. They are not fatwas and can leave out conditions and exceptions. Always check the wording in the book itself, and ask the office of Ayatollah Sistani if you are unsure."),
    ("How do I work out my khums?",
     "Read chapter 6, The One Fifth Tax, on page 423 of the book. Then use the free Qums calculator on this site, which adds up your savings, removes exempt money and shows the 20 percent due with Sahm e Imam and Sahm e Sadat. Check the result against the book before you pay."),
]

SOURCES = [
    ("Islamic Laws, 4th edition 2023 (PDF), official website of the office of Ayatollah Sistani", PDF),
    ("Questions and answers, official website of the office of Ayatollah Sistani", QA),
    ("Send a question to the office of Ayatollah Sistani", ASK),
]

# ---------------------------------------------------------------- shell from the PR page
pr = open(os.path.join(SITE, "pr-points-calculator.html"), encoding="utf-8").read()
head_pre = pr[: pr.find("<title>")]
nav = pr[pr.find("<nav>"): pr.find('<header class="page-hero pr-hero">')]
foot = pr[pr.find("<footer"): pr.find("</footer>") + len("</footer>")]
about = open(os.path.join(SITE, "about.html"), encoding="utf-8").read()
person = None
for blk in re.findall(r'<script type="application/ld\+json"[^>]*>([\s\S]*?)</script>', about):
    for n in json.loads(blk).get("@graph", []):
        if n.get("@type") == "Person":
            person = n
assert person, "Person node not found"
pid = person.get("@id", "https://syedcreates.com/#person")


def words(s):
    return len(s.split())


for q, a in FAQ:
    assert 40 <= words(a) <= 70, (q, words(a))
assert 40 <= words(LEDE) <= 88, words(LEDE)
assert 70 <= len(DESC) <= 160, len(DESC)
assert 30 <= len(TITLE) <= 60, len(TITLE)
CH = [c for _, _, cs in GROUPS for c in cs]
assert sorted(c[0] for c in CH) == list(range(1, 39)), "every chapter 1 to 38 listed once"

book = {"@type": "Book", "@id": URL + "#book", "name": "Islamic Laws: According to the Fatwas of His Eminence al-Sayyid Ali al-Husayni al-Sistani",
        "bookEdition": "4th edition", "datePublished": "2023", "inLanguage": "en",
        "author": {"@type": "Person", "name": "Ali al-Husayni al-Sistani"},
        "translator": {"@type": "Person", "name": "Mohammed Ali Ismail"},
        "publisher": {"@type": "Organization", "name": "The World Federation of Khoja Shia Ithna-Asheri Muslim Communities"},
        "isbn": "9781789910711", "url": PDF, "isAccessibleForFree": True,
        "encoding": {"@type": "MediaObject", "contentUrl": PDF, "encodingFormat": "application/pdf"},
        "hasPart": [{"@type": "Chapter", "position": n, "name": f"{t} ({a})" if a else t, "pageStart": p} for n, t, a, p, _ in sorted(CH)]}
graph = [
    person,
    {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
     "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en", "datePublished": DATE, "dateModified": DATE,
     "breadcrumb": {"@id": URL + "#breadcrumb"}, "about": {"@id": URL + "#book"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG}},
    {"@type": "Article", "@id": URL + "#article", "headline": "Shia Islamic laws, made simple: a reading guide to Ayatollah Sistani's Islamic Laws",
     "description": DESC, "author": {"@id": pid}, "publisher": {"@id": pid}, "datePublished": DATE, "dateModified": DATE,
     "mainEntityOfPage": {"@id": URL + "#webpage"}, "image": OG_IMG, "inLanguage": "en", "about": {"@id": URL + "#book"}},
    book,
    {"@type": "DefinedTermSet", "@id": URL + "#terms", "name": "Key terms in Islamic Laws, in plain English",
     "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "alternateName": alt, "description": d} for t, alt, d in TERMS]},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
        {"@type": "ListItem", "position": 2, "name": "Qums calculator", "item": "https://syedcreates.com/qums"},
        {"@type": "ListItem", "position": 3, "name": "Shia Islamic laws", "item": URL}]},
    {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

head = (
    head_pre
    + "<script>document.documentElement.classList.add('js')</script>\n"
    + f"<title>{esc(TITLE)}</title>\n"
    + f'<meta name="description" content="{esc(DESC)}">\n'
    + f'<link rel="canonical" href="{URL}">\n'
    + '<meta name="robots" content="index, follow, max-image-preview:large">\n'
    + '<meta name="author" content="Syed Hadi">\n<meta name="theme-color" content="#5b3df5">\n'
    + '<meta property="og:type" content="article">\n<meta property="og:site_name" content="Syed Hadi">\n'
    + '<meta property="og:locale" content="en_IN">\n'
    + f'<meta property="og:url" content="{URL}">\n<meta property="og:title" content="{esc(TITLE)}">\n'
    + f'<meta property="og:description" content="{esc(DESC)}">\n<meta property="og:image" content="{OG_IMG}">\n'
    + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    + '<meta property="og:image:alt" content="Shia Islamic laws made simple: a reading guide to Ayatollah Sistani\'s Islamic Laws">\n'
    + f'<meta property="article:published_time" content="{DATE}">\n<meta property="article:modified_time" content="{DATE}">\n'
    + '<meta name="twitter:card" content="summary_large_image">\n'
    + f'<meta name="twitter:title" content="{esc(TITLE)}">\n<meta name="twitter:description" content="{esc(DESC)}">\n'
    + f'<meta name="twitter:image" content="{OG_IMG}">\n'
    + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
    + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
    + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
    + '<link rel="preload" href="/assets/fonts/web/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preconnect" href="https://www.sistani.org">\n'
    + '<link rel="stylesheet" href="/assets/site.css?v=20261230a">\n'
    + f'<link rel="stylesheet" href="/assets/shia-laws.css?v={V}">\n'
    + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
)

BOOK_ICO = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
            '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>')

hero = f"""<header class="page-hero sl-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/qums">Qums calculator</a> / Shia Islamic laws</div>
    <div class="sl-kick"><span>Islamic Laws, 4th edition 2023</span><span>38 chapters, plain English map</span><span>Free to read</span></div>
    <h1 class="display">{esc(H1)}: <span class="tg1">read Ayatollah Sistani's Islamic Laws</span></h1>
    <p>{esc(LEDE)}</p>
    <p class="sl-by">Guide by <a href="/about">Syed Hadi</a> · <time datetime="{DATE}">Published {DATE_H}</time> · Book from the official website of the office of Ayatollah Sistani</p>
    <div class="sl-cta"><a class="btn btn-primary" href="#read">Read the book</a><a class="btn sl-ghost" href="#chapters">Find a chapter</a><a class="btn sl-ghost" href="#terms">Key terms</a></div>
  </div>
</header>
"""

read_sec = f"""<section class="bx-sec sl-sec" id="read"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Read</span>
  <h2 class="display">Read <span class="t6">Islamic Laws</span> online</h2>
  <p class="sl-sub">The full book, loaded from sistani.org. Page numbers in the chapter map are the numbers printed on the book's pages, so type the chapter name into your viewer's search if the page count looks different.</p></div>
  <div class="sl-viewer">
    <div class="sl-bar">
      <div class="sl-book"><span class="sl-ico">{BOOK_ICO}</span><div><b>Islamic Laws, 4th edition (2023)</b><small>Fatwas of Ayatollah Sistani · English · PDF</small></div></div>
      <div class="sl-actions">
        <span class="sl-seg" role="group" aria-label="Choose a viewer"><button type="button" data-sl-view="direct" aria-pressed="false">Built in viewer</button><button type="button" data-sl-view="google" aria-pressed="false">Google viewer</button></span>
        <a href="{PDF}" target="_blank" rel="noopener">Open in new tab</a>
        <a href="{PDF}" download rel="noopener">Download PDF</a>
      </div>
    </div>
    <div class="sl-frame">
      <div class="sl-load" id="sl-load"><div><b>Loading the book...</b><br>It is a large file. If nothing appears, switch viewer or use Open in new tab.</div></div>
      <iframe id="sl-frame" data-pdf="{PDF}" title="Islamic Laws by Ayatollah Sistani, 4th edition 2023, PDF" loading="lazy" allowfullscreen></iframe>
      <noscript><iframe src="{PDF}" title="Islamic Laws by Ayatollah Sistani, PDF"></iframe></noscript>
    </div>
    <p class="sl-help">Not loading on your phone? Tap Google viewer, or Open in new tab to use your phone's PDF reader.</p>
  </div>
</div></section>
"""

STEPS = [
    ("Read chapter 1 first", "Following a Jurist (Taqlid) on page 1 explains who you follow and how to read precautions."),
    ("Learn the five rulings", "Every rule is one of five kinds, from obligatory to forbidden. The scale below shows them."),
    ("Find your topic", "Use the chapter map and search box below. Each card shows the page printed in the book."),
    ("Ask when unsure", "Check the official questions and answers, or send your question to the office of Ayatollah Sistani."),
]
start_sec = ('<section class="bx-sec sl-sec sl-alt" id="start"><div class="wrap">'
             '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Start here</span>'
             '<h2 class="display">How do I read <span class="t6">this book</span>?</h2>'
             '<p class="sl-sub">It is almost 800 pages. You do not read it cover to cover. Read chapter 1, then go straight to the topic you need.</p></div>'
             '<ol class="sl-steps">' + "".join(f"<li><b>{esc(t)}</b><p>{esc(d)}</p></li>" for t, d in STEPS) + "</ol>"
             '<div class="sl-scale" aria-label="The five kinds of ruling">'
             + "".join(f'<div class="{c}"><small>{esc(en)}</small><b>{esc(ar)}</b><p>{esc(d)}</p></div>' for ar, en, d, c in SCALE)
             + '</div></div></section>\n')


def chap(n, t, a, p, d):
    key = " ".join([t, a, d, str(n)]).lower()
    ar = f" <em>({esc(a)})</em>" if a else ""
    extra = ' · <a href="/qums">Qums calculator</a>' if n == 6 else ""
    return (f'<li class="sl-chap" data-k="{esc(key)}"><span class="sl-n">Chapter {n}</span><b>{esc(t)}{ar}</b>'
            f'<p>{esc(d)}</p><span class="sl-pg">Book page {p}{extra}</span></li>')


groups_html = "".join(
    f'<div class="sl-group"><h3>{esc(g)} <i>{len(cs)}</i></h3><p>{esc(gd)}</p><ul class="sl-chaps">'
    + "".join(chap(*c) for c in cs) + "</ul></div>" for g, gd, cs in GROUPS)
back_html = ('<div class="sl-group"><h3>At the back of the book <i>4</i></h3><p>Useful references after chapter 38.</p><ul class="sl-chaps">'
             + "".join(f'<li class="sl-chap" data-k="{esc(t.lower())}"><span class="sl-n">Appendix</span><b>{esc(t)}</b><span class="sl-pg">Book page {p}</span></li>' for t, p in BACK)
             + "</ul></div>")
chapters_sec = f"""<section class="bx-sec sl-sec" id="chapters"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Chapter map</span>
  <h2 class="display">What is in each <span class="t6">chapter</span>?</h2>
  <p class="sl-sub">All 38 chapters in seven everyday groups, each in one plain sentence. These notes say what a chapter covers, not what it rules.</p></div>
  <div class="sl-find"><input id="sl-q" type="search" placeholder="Search chapters, for example wudu, khums, marriage, loan" aria-label="Search chapters"><span class="sl-count" id="sl-count" aria-live="polite">{len(CH)} chapters and {len(BACK)} appendices</span></div>
  {groups_html}{back_html}
  <p class="sl-none" id="sl-none">No chapter matches that. Try a simpler word, or search inside the book with your viewer's search.</p>
</div></section>
"""

terms_sec = ('<section class="bx-sec sl-sec sl-alt" id="terms"><div class="wrap">'
             '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Key terms</span>'
             '<h2 class="display">What do the <span class="t6">key terms</span> mean?</h2>'
             '<p class="sl-sub">The words you will meet on almost every page, in plain English. The book has a full glossary on page 765.</p></div>'
             '<dl class="sl-terms">' + "".join(f"<div><dt>{esc(t)} <span>({esc(a)})</span></dt><dd>{esc(d)}</dd></div>" for t, a, d in TERMS)
             + '</dl><p class="sl-note"><b>Please note.</b> This page is a reading guide written to make the book easier to use. '
             'It is not a fatwa and it leaves out conditions and exceptions. For any ruling, read the book itself, the '
             f'<a href="{QA}" target="_blank" rel="noopener">official questions and answers</a>, or '
             f'<a href="{ASK}" target="_blank" rel="noopener">send a question to the office of Ayatollah Sistani</a>.</p>'
             '</div></section>\n')

faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
           '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
           f'<div class="sp-faq-list">{faq_items}</div></div></section>\n')

src_sec = ('<section class="bx-sec sl-sec" id="sources"><div class="wrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Sources</span>'
           '<h2 class="display">Where does this <span class="t6">book</span> come from?</h2></div>'
           '<ul class="sl-src">' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in SOURCES)
           + '</ul><p class="sl-sub">The book is translated and annotated by Mohammed Ali Ismail and published by the World Federation of '
           'Khoja Shia Ithna-Asheri Muslim Communities (ISBN 978-1-78991-071-1). The PDF stays on sistani.org and is shown here as published. '
           'Working out your khums? Use the <a href="/qums">Qums calculator</a>. Counting your daily Rajab recitations? Use the <a href="/rajab">Rajab dhikr tracker</a>, then the <a href="/shaban">Sha'ban</a> and <a href="/ramadhan">Ramadan</a> amaal guides.</p></div></section>\n')

page = (head + '<body data-page="shia-laws">\n' + nav + hero + '<main id="main">\n'
        + read_sec + start_sec + chapters_sec + terms_sec + faq_sec + src_sec + "</main>\n" + foot + "\n"
        + '<script src="/assets/common.js?v=20261103b"></script>\n'
        + '<script src="/assets/search.js?v=20261106b" defer></script>\n'
        + f'<script src="/assets/shia-laws.js?v={V}" defer></script>\n</body>\n</html>\n')
assert "—" not in page and "–" not in page, "dash found"
open(os.path.join(SITE, "shia-laws.html"), "w", encoding="utf-8").write(page)
print("wrote site/shia-laws.html", len(page), "bytes; lede words", words(LEDE), "; desc", len(DESC))
