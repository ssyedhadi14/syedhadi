#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-14
Purpose: Builds site/rajab.html, a daily Rajab dhikr tracker: six recitations (256 a day) with tap counters,
         day by day through the month, a 30 day view and monthly totals. Progress is saved in the browser on
         every tap and, after an optional Google sign-in, synced to the reader's account (site/assets/rajab.js,
         route "rajab" in functions/api/ielts/[[path]].js). Daily counts follow the Rajab dhikr chart prepared
         by Ali Taghikhani from the general acts of Rajab in Mafatih al-Jinan. Head, nav and footer are reused
         from site/pr-points-calculator.html so the shell matches the rest of the site. Also draws the share image.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/rajab_page.py && python3 build/llms_build.py && python3 build/audit_seo_geo.py
"""
import html
import json
import os
import re

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
URL = "https://syedcreates.com/rajab"
DATE = "2026-12-14"
DATE_H = "14 Dec 2026"
V = "20261215b"
TITLE = "Rajab Daily Dhikr Tracker: 256 Recitations, Saved"
DESC = ("Count your daily Rajab dhikr with tap counters for six recitations, see all 30 days at a glance, "
        "and keep your progress saved on any device.")
H1 = "Rajab daily dhikr tracker"
LEDE = ("Rajab is the month of seeking forgiveness. This tracker holds the daily recitations of the month, 256 "
        "in all, with a tap counter for each one. Recite a phrase in full, tap once, and your count is saved "
        "straight away. Move between the 30 days, see the whole month at a glance, and pick up where you left off.")
OG_IMG = "https://syedcreates.com/img/covers/og/rajab.jpg"
MAFATIH = "https://www.duas.org/pdfs/Rajab%20Amaal%20-%20duas.org.pdf"
SOURCES = [
    ("Rajab Amaal: general acts for the month (duas.org, from Mafatih al-Jinan)", MAFATIH),
    ("Merits of the month of Rajab, excerpted from Mafatih al-Jinan (al-islam.org)", "https://al-islam.org/node/42494"),
    ("Rajab (WikiShia)", "https://en.wikishia.net/view/Rajab"),
    ("Rajab Dhikr, the original daily guide by Ali Taghikhani", "https://rajab-guide.netlify.app/"),
]


def esc(s):
    return html.escape(s, quote=True)


# (key, number label, name, times a day, [arabic lines], transliteration, meaning, monthly goal or None)
ITEMS = [
    ("shahada", "1", "Declaration of faith", 34, ["لَا إِلٰهَ إِلَّا اللَّهُ"],
     "Lā ilāha illallāh.", "There is no god but Allah.", 1000),
    ("istighfar", "2", "Seeking forgiveness", 34,
     ["أَسْتَغْفِرُ اللَّهَ ذِي الْجَلَالِ وَالْإِكْرَامِ مِنْ جَمِيعِ الذُّنُوبِ وَالْآثَامِ"],
     "Astaghfirullāha dhil-jalāli wal-ikrāmi min jamīʿidh-dhunūbi wal-āthām.",
     "I ask forgiveness of Allah, Lord of majesty and honour, for every sin and every wrong.", 1000),
    ("tawbah", "3", "Forgiveness and repentance", 14,
     ["أَسْتَغْفِرُ اللَّهَ الَّذِي لَا إِلٰهَ إِلَّا هُوَ وَحْدَهُ لَا شَرِيكَ لَهُ وَأَتُوبُ إِلَيْهِ"],
     "Astaghfirullāhal-ladhī lā ilāha illā huwa, waḥdahu lā sharīka lahu, wa atūbu ilayh.",
     "I ask forgiveness of Allah, there is no god but He, alone, with no partner, and I turn to Him in repentance.", 400),
    ("day", "4a", "Daytime repentance", 70, ["أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ"],
     "Astaghfirullāha wa atūbu ilayh.", "I ask forgiveness of Allah and turn to Him in repentance. Recite these 70 in the daytime.", None),
    ("night", "4b", "Nighttime repentance", 70, ["أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ"],
     "Astaghfirullāha wa atūbu ilayh.", "The same words again, 70 times after sunset.", None),
    ("tawhid", "5", "Surah al-Tawhid (al-Ikhlas)", 34,
     ["بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", "قُلْ هُوَ اللَّهُ أَحَدٌ", "اللَّهُ الصَّمَدُ", "لَمْ يَلِدْ وَلَمْ يُولَدْ", "وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ"],
     "Bismillāhir-Raḥmānir-Raḥīm. Qul huwallāhu aḥad. Allāhuṣ-ṣamad. Lam yalid wa lam yūlad. Wa lam yakun lahu kufuwan aḥad.",
     "In the name of Allah, the Most Compassionate, the Most Merciful. Say: He is Allah, the One. Allah, the Eternal. "
     "He begets not, nor was He begotten. And there is none like Him. Each count is the whole surah.", 1000),
]
assert sum(i[3] for i in ITEMS) == 256

STEPS = [
    ("Set your first day", "Rajab starts with the new moon. Below the counters, choose the date your community began the month if it differs."),
    ("Recite, then tap", "Say each phrase in full, then tap its large counter once. The minus button fixes a slip."),
    ("Spread it through the day", "There is no need to sit for all 256 at once. Keep the daytime and nighttime sets for their times."),
    ("Come back tomorrow", "Your counts save after every tap. Tap a day in the month view to catch up on one you missed."),
]

FAQ = [
    ("What should I recite every day in Rajab?",
     "This tracker follows a daily plan of six recitations from the general acts of Rajab: the declaration of faith 34 times, "
     "two prayers for forgiveness 34 and 14 times, a short repentance 70 times by day and 70 by night, and Surah al-Tawhid "
     "34 times. That is 256 a day, about 11 minutes."),
    ("Why 34 times a day and not 1,000?",
     "The narrations encourage 1,000 recitations over the month. Spread across the days, 34 a day gives 986 in a 29 day "
     "month and 1,020 in a 30 day month. If your Rajab has 29 days, add 14 more of the first, second and fifth recitations "
     "on any day to reach 1,000."),
    ("Is my progress saved if I close the page?",
     "Yes. Every tap is saved in your browser straight away, so you can close the tab and come back later on the same "
     "device. Sign in with Google if you also want your counts on your phone and your laptop. Counts made offline sync "
     "when you reconnect, and the newest edit of each day wins."),
    ("When does Rajab start this year?",
     "Rajab 1448 begins on 10 December 2026 by the Umm al-Qura calendar, which this page uses by default. Many communities "
     "start a day or two later after sighting the moon. Choose your own first day under the counters and every date on "
     "the page moves with it."),
    ("Are these recitations obligatory?",
     "No. They are recommended acts, not duties, and missing a day is not a sin. Do what you can with attention and "
     "sincerity. A few recitations said with presence of heart are better than many said in a rush, so take your time "
     "and keep the month gentle."),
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

graph = [
    person,
    {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
     "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en", "datePublished": DATE, "dateModified": DATE,
     "breadcrumb": {"@id": URL + "#breadcrumb"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMG},
     "mainEntity": {"@id": URL + "#app"}},
    {"@type": "WebApplication", "@id": URL + "#app", "name": "Rajab daily dhikr tracker", "url": URL,
     "applicationCategory": "LifestyleApplication", "operatingSystem": "Any, in a web browser", "isAccessibleForFree": True,
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "description": DESC, "author": {"@id": pid},
     "featureList": ["Tap counters for six daily recitations", "30 day month view", "Monthly totals against the 1,000 goal",
                     "Progress saved in the browser", "Optional sync across devices with Google sign-in",
                     "Moon sighting adjustment for the first day of Rajab"]},
    {"@type": "HowTo", "@id": URL + "#howto", "name": "How to complete the daily Rajab dhikr", "totalTime": "PT11M",
     "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": d} for i, (t, d) in enumerate(STEPS)]},
    {"@type": "ItemList", "@id": URL + "#recitations", "name": "Daily Rajab recitations", "numberOfItems": len(ITEMS),
     "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{it[2]}, {it[3]} times a day"} for i, it in enumerate(ITEMS)]},
    {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
        {"@type": "ListItem", "position": 2, "name": "Shia Islamic laws", "item": "https://syedcreates.com/shia-laws"},
        {"@type": "ListItem", "position": 3, "name": "Rajab dhikr tracker", "item": URL}]},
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
    + '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Syed Hadi">\n'
    + '<meta property="og:locale" content="en_IN">\n'
    + f'<meta property="og:url" content="{URL}">\n<meta property="og:title" content="{esc(TITLE)}">\n'
    + f'<meta property="og:description" content="{esc(DESC)}">\n<meta property="og:image" content="{OG_IMG}">\n'
    + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    + '<meta property="og:image:alt" content="Rajab daily dhikr tracker: 256 recitations a day, progress saved">\n'
    + '<meta name="twitter:card" content="summary_large_image">\n'
    + f'<meta name="twitter:title" content="{esc(TITLE)}">\n<meta name="twitter:description" content="{esc(DESC)}">\n'
    + f'<meta name="twitter:image" content="{OG_IMG}">\n'
    + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
    + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
    + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
    + '<link rel="preload" href="/assets/fonts/web/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>'
    + '<link rel="preload" href="/assets/fonts/web/amiri-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
    + '<link rel="stylesheet" href="/assets/site.css?v=20261207c">\n'
    + f'<link rel="stylesheet" href="/assets/rajab.css?v={V}">\n'
    + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
)

hero = f"""<header class="page-hero rj-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/shia-laws">Shia Islamic laws</a> / Rajab dhikr tracker</div>
    <div class="rj-moonmark" aria-hidden="true">☾</div>
    <div class="rj-kick"><span>Remembrance</span><span>Forgiveness</span><span>Reflection</span></div>
    <h1 class="display">{esc(H1)}: <span class="tg1">count, save and complete every day</span></h1>
    <p>{esc(LEDE)}</p>
    <p class="rj-by">Built by <a href="/about">Syed Hadi</a> · <time datetime="{DATE}">Published {DATE_H}</time> · Daily plan from the guide by Ali Taghikhani</p>
    <div class="rj-cta"><a class="btn btn-primary" href="#rj-panel">Start today's dhikr</a><a class="btn rj-ghost" href="#month">See the month</a><a class="btn rj-ghost" href="#goals">Monthly goals</a></div>
  </div>
</header>
"""


def item_card(i, it):
    key, num, name, times, ar, tr, en, _ = it
    arabic = "".join(f'<p class="rj-ar" lang="ar" dir="rtl">{esc(a)}</p>' for a in ar)
    return f"""<article class="rj-item" data-name="{esc(name)}" id="rj-item-{key}">
      <div class="rj-ihead"><span class="rj-num">{num}</span><div><h3>{esc(name)}</h3><small>{times} times a day</small></div></div>
      <div class="rj-words">{arabic}<p class="rj-tr">{esc(tr)}</p><p class="rj-en">{esc(en)}</p></div>
      <div class="rj-count">
        <button type="button" class="rj-minus" aria-label="Take one away from {esc(name)}">&minus;</button>
        <button type="button" class="rj-tap"><span class="rj-ring" style="--p:0"></span><span class="rj-tapin"><b class="rj-n">0</b><span class="rj-of">/ {times}</span><em>Tap +1</em><i class="rj-tick" aria-hidden="true">✓</i></span></button>
        <span class="rj-gap" aria-hidden="true"></span>
      </div>
    </article>"""


app_sec = f"""<section class="rj-app-sec" id="rj-app" aria-label="Rajab dhikr tracker"><div class="wrap">
  <p class="rj-pre" id="rj-pre" hidden></p>
  <div class="rj-panel" id="rj-panel">
    <div class="rj-top">
      <div class="rj-nav">
        <button type="button" class="rj-arrow" id="rj-prev" aria-label="Previous day">&lsaquo;</button>
        <div class="rj-when"><span class="rj-tag" id="rj-tag">Today</span><b id="rj-day">Day 1 of Rajab</b><small id="rj-date"></small></div>
        <button type="button" class="rj-arrow" id="rj-next" aria-label="Next day">&rsaquo;</button>
      </div>
      <div class="rj-score"><b id="rj-total">0 / 256</b><span id="rj-pct">0%</span></div>
      <div class="rj-prog" id="rj-prog" role="progressbar" aria-label="Today's progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i id="rj-bar"></i></div>
      <div class="rj-meta"><span class="rj-sync" id="rj-sync" aria-live="polite">Saved on this device</span><button type="button" class="rj-link" id="rj-today" hidden>Back to today</button></div>
    </div>
    <p class="rj-help">Recite each phrase in full, then tap its counter once. Every tap is saved. You can spread the recitations through the day.</p>
    <div class="rj-items">{"".join(item_card(i, it) for i, it in enumerate(ITEMS))}</div>
    <div class="rj-done" id="rj-done" hidden><b>Day complete. May Allah accept it.</b><span>All 256 recitations are counted for this day.</span></div>
    <div class="rj-tools">
      <button type="button" class="btn rj-ghost" id="rj-wake" aria-pressed="false">Keep screen on</button>
      <button type="button" class="btn rj-ghost" id="rj-share">Share this guide</button>
      <button type="button" class="btn rj-ghost rj-warn" id="rj-reset">Reset this day</button>
    </div>
  </div>

  <div class="rj-side">
    <div class="rj-card" id="rj-guest">
      <h2 class="rj-h3">Keep it on every device</h2>
      <p>Your counts are already saved in this browser. Sign in with Google to see them on your phone and laptop too.</p>
      <div class="rj-gsi" id="rj-gsi"><span class="rj-muted">Loading sign-in...</span></div>
      <p class="rj-gmsg" id="rj-gmsg" aria-live="polite"></p>
      <small>We keep your name, email, photo and your Rajab counts, nothing else. <a href="/privacy#s-rajab">Privacy</a></small>
    </div>
    <div class="rj-card" id="rj-acct" hidden>
      <div class="rj-user"><img id="rj-avatar" alt="" width="40" height="40" hidden referrerpolicy="no-referrer"><div><b id="rj-uname"></b><small id="rj-uemail"></small></div></div>
      <p>Your counts sync to your account after every tap.</p>
      <div class="rj-acts"><button type="button" class="rj-link" id="rj-signout">Sign out</button><button type="button" class="rj-link rj-warn" id="rj-delete">Delete my Rajab data</button></div>
    </div>
    <div class="rj-card">
      <label class="rj-h3" for="rj-moon">When did Rajab begin for you?</label>
      <p>Pick the date of 1 Rajab where you live. Every day on this page follows it.</p>
      <select id="rj-moon"></select>
    </div>
  </div>
</div></section>
"""

month_sec = """<section class="bx-sec rj-sec rj-alt" id="month"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Your month</span>
  <h2 class="display">How is my <span class="t6">Rajab</span> going?</h2>
  <p class="rj-sub">Each square is one day of Rajab. It fills as you count. Tap a day to open it, catch up or check what you did. <b id="rj-fulldays">0 days complete</b>.</p></div>
  <div class="rj-grid" id="rj-grid"></div>
</div></section>
"""

goal_rows = "".join(
    f'<tr data-total="{i}" data-goal="{it[7]}"><th scope="row">{esc(it[2])}</th><td>{it[3]} a day</td><td>{it[7]:,}</td>'
    f'<td><span class="rj-tv">0</span><span class="rj-tb"><i></i></span></td></tr>'
    for i, it in enumerate(ITEMS) if it[7])
goal_rows = goal_rows.replace('<tr data-total="5"', '<tr data-total="rep"><th scope="row">Daytime and nighttime repentance</th><td>70 by day, 70 by night</td><td>Every day</td>'
                              '<td><span class="rj-tv">0</span><span class="rj-tb"><i></i></span></td></tr><tr data-total="5"')
goals_sec = f"""<section class="bx-sec rj-sec" id="goals"><div class="wrap">
  <div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Monthly goals</span>
  <h2 class="display">How many times over the <span class="t6">whole month</span>?</h2>
  <p class="rj-sub">The narrations speak of 1,000 recitations in Rajab. The daily counts split that across the month, and your running totals are below.</p></div>
  <div class="rj-tablewrap" tabindex="0" role="region" aria-label="Rajab totals table"><table class="rj-table"><thead><tr><th scope="col">Recitation</th><th scope="col">Daily</th><th scope="col">Month goal</th><th scope="col">Your total</th></tr></thead>
  <tbody>{goal_rows}</tbody></table></div>
  <p class="rj-note"><b>A 29 day Rajab?</b> 34 a day comes to 986. Add 14 more of the declaration of faith, seeking forgiveness and Surah al-Tawhid on any day to reach 1,000. In a 30 day month, 34 a day already passes it.</p>
</div></section>
"""

steps_sec = ('<section class="bx-sec rj-sec rj-alt" id="how"><div class="wrap">'
             '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">How to use it</span>'
             '<h2 class="display">How do I use this <span class="t6">tracker</span>?</h2>'
             '<p class="rj-sub">About 11 minutes a day, in four simple habits. These are recommended acts, not obligations, so go at your own pace.</p></div>'
             '<ol class="rj-steps">' + "".join(f"<li><b>{esc(t)}</b><p>{esc(d)}</p></li>" for t, d in STEPS) + "</ol>"
             '<p class="rj-note">Want to read the rulings behind your worship? See <a href="/shia-laws">Ayatollah Sistani\'s Islamic Laws, made simple</a>, '
             'and work out your yearly khums with the <a href="/qums">Qums calculator</a>. When Rajab ends, carry on with the '
             '<a href="/shaban">Sha\'ban amaal guide and tracker</a>, then the <a href="/ramadhan">Ramadan amaal guide and tracker</a>.</p></div></section>\n')

faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
           '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
           f'<div class="sp-faq-list">{faq_items}</div></div></section>\n')

src_sec = ('<section class="bx-sec rj-sec" id="sources"><div class="wrap">'
           '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Sources</span>'
           '<h2 class="display">Where do these <span class="t6">recitations</span> come from?</h2></div>'
           '<p class="rj-sub">They are among the general acts of Rajab, recommended for every day of the month, as gathered in Mafatih al-Jinan. '
           'The daily counts follow the Rajab dhikr chart shared by Seyed Mohsen Mousavi and the web guide prepared by Ali Taghikhani, '
           'with thanks to both. For any question of practice, follow your own marja and your community\'s moon sighting.</p>'
           '<ul class="rj-src">' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in SOURCES)
           + '</ul>'
           '<div class="rj-close"><p class="rj-ar" lang="ar" dir="rtl">اللَّهُمَّ صَلِّ عَلَىٰ مُحَمَّدٍ وَآلِ مُحَمَّدٍ وَعَجِّلْ فَرَجَهُمْ</p>'
           '<p>O Allah, send blessings on Muhammad and the family of Muhammad, and hasten their relief. '
           'May Allah accept our worship and forgive our sins. Please remember us in your prayers.</p></div>'
           '</div></section>\n')

page = (head + '<body data-page="rajab">\n' + nav + hero + '<main id="main">\n'
        + app_sec + month_sec + goals_sec + steps_sec + faq_sec + src_sec + "</main>\n" + foot + "\n"
        + '<script src="/assets/common.js?v=20261103b"></script>\n'
        + '<script src="/assets/search.js?v=20261106b" defer></script>\n'
        + f'<script src="/assets/rajab.js?v={V}" defer></script>\n</body>\n</html>\n')
assert "—" not in page and "–" not in page, "dash found"
open(os.path.join(SITE, "rajab.html"), "w", encoding="utf-8").write(page)
print("wrote site/rajab.html", len(page), "bytes; lede words", words(LEDE), "; desc", len(DESC))

# ---------------------------------------------------------------- share image
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FR = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
if os.path.exists(FB):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (13, 11, 26))
    glow = Image.new("RGB", (W, H), (13, 11, 26))
    gd = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        a = (520 - r) / 520
        gd.ellipse((W - 230 - r, -100 - r, W - 230 + r, -100 + r), fill=tuple(int(13 + (c - 13) * a * 0.55) for c in (91, 61, 245)))
    im = Image.blend(im, glow, 0.9)
    dr = ImageDraw.Draw(im)
    # crescent
    dr.ellipse((930, 90, 1110, 270), fill=(236, 230, 255))
    dr.ellipse((975, 70, 1145, 240), fill=tuple(int(13 + (c - 13) * 0.42) for c in (91, 61, 245)))
    fk, fb, fs = ImageFont.truetype(FR, 30), ImageFont.truetype(FB, 74), ImageFont.truetype(FR, 34)
    dr.text((80, 80), "REMEMBRANCE · FORGIVENESS · REFLECTION", font=fk, fill=(201, 191, 255))
    dr.text((80, 150), "Rajab daily", font=fb, fill=(255, 255, 255))
    dr.text((80, 238), "dhikr tracker", font=fb, fill=(255, 255, 255))
    dr.text((80, 350), "256 recitations a day · progress saved", font=fs, fill=(220, 214, 255))
    for i in range(30):
        x, y = 80 + i * 34, 470
        dr.rounded_rectangle((x, y, x + 24, y + 10), 5, fill=(124, 98, 255) if i < 5 else (52, 46, 80))
    dr.text((80, 530), "syedcreates.com/rajab", font=ImageFont.truetype(FR, 26), fill=(167, 159, 208))
    out = os.path.join(SITE, "img", "covers", "og", "rajab.jpg")
    im.save(out, "JPEG", quality=86, optimize=True, progressive=True)
    print("wrote", os.path.relpath(out, ROOT))
