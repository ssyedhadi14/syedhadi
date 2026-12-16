#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-16
# Purpose: Build site/copywriting.html, a simple editorial page that honours writing well and embeds the free
#          "Swipe Files for the Lazy Copywriter" PDF (FreelanceWriting.com, shared unaltered as its notice allows).
#          Nav, footer and shared head tags are copied from site/parents.html so the page matches the live site.
#          Assets: site/downloads/swipe-files-for-the-lazy-copywriter.pdf, site/img/downloads/<file>-book.webp,
#          site/img/covers/og/copywriting.webp. Idempotent.
# Owner: Syed Hadi
# Usage: python3 build/copywriting_page.py
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SLUG = "copywriting"
URL = f"https://syedcreates.com/{SLUG}"
PDF = "/downloads/swipe-files-for-the-lazy-copywriter.pdf"
BOOK = "/img/downloads/swipe-files-for-the-lazy-copywriter-book.webp"
OG = "https://syedcreates.com/img/covers/og/copywriting.webp"
TITLE = "Copywriting: Write Well, Plus a Free Swipe File | Syed Hadi"
DESC = ("A tribute to writing well: six habits of clear copy, how to use a swipe file, and a free 205 page "
        "PDF with 2,000+ headlines, openers and closers to read online.")
PUB, MOD = "2026-12-16", "2026-12-16"

CHAPTERS = [
    ("Killer Article Titles", 5), ("Benefits", 10), ("Bombastic Blog Post Subject Lines", 15), ("Bonuses", 20),
    ("High Converting Bullet Points", 26), ("Call to Action Closers", 40), ("Comparisons", 50),
    ("The Moment of Decision", 56), ("Email Marketing Subject Lines", 62), ("Follow Ups and Follow Throughs", 67),
    ("Getting an Idea Across", 73), ("Persuasive Guarantees", 79), ("Headlines", 93), ("Newspaper Ads", 114),
    ("Hypnotic Openings", 121), ("Personal Branding", 143), ("Powerful Post Scripts", 148),
    ("Engaging Questions", 178), ("Social Media Attention Grabbers", 183), ("Sub Headlines", 191),
]

HABITS = [
    ("Write to one person", "Picture a single reader with a real problem, then explain it the way you would across a table. A crowd is hard to talk to. A person is easy."),
    ("Lead with what they get", "Readers care about the result, not your process. Put the benefit in the first line and the how after it."),
    ("Choose the plain word", "Use beats utilise. Help beats facilitate. Plain words travel further, faster and to more people."),
    ("Make every line earn the next", "Read your draft and ask of each sentence: would they miss it if it were gone? If not, cut it, however much you like it."),
    ("Be specific", "Saves six hours a week beats saves time. Numbers, names and small details are what make a claim believable."),
    ("Ask for one thing", "End with a single, clear next step. Two calls to action usually earn zero clicks."),
]

FAQ = [
    ("Is this swipe file free to download?",
     "Yes. Swipe Files for the Lazy Copywriter is a free ebook from FreelanceWriting.com. Read it on this page or download the PDF. Its notice allows sharing the PDF in full as long as it is not altered, so it is shared here exactly as published."),
    ("Can I use these lines in my own copy?",
     "Use them as starting points, not finished copy. Borrow the structure of a line, then fill it with your own reader's words, your own proof and your own voice. That is how a swipe becomes copy that is yours."),
    ("Who is this swipe file for?",
     "Anyone who writes to persuade: founders writing a landing page, marketers writing emails and ads, freelancers on a deadline, and students learning copywriting. It is most useful when you are stuck on a first draft."),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def shell():
    h = (SITE / "parents.html").read_text(encoding="utf-8")
    shared_head = re.search(r'<link rel="icon".*?site\.css[^"]*">', h, re.S).group(0)
    nav = re.search(r'<a class="skip".*?(?=<main)', h, re.S).group(0)
    foot = re.search(r'<footer class="site-foot">.*?search\.js[^<]*</script>', h, re.S).group(0)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
    person = next(n for n in ld["@graph"] if n.get("@id") == "https://syedcreates.com/#person")
    return shared_head, nav, foot, person


CSS = """
.cw{--paper:#f7f1e6;--paper-2:#efe6d5;--rule:#e4d8c3;--ink-c:#1b1712;--ink-c2:#4b4338;--ink-c3:#7a6f60;--red:#9b3a2e;--sheet:#fffdf8}
[data-theme="dark"] .cw{--paper:#14120f;--paper-2:#1c1915;--rule:#2e2923;--ink-c:#f3ece0;--ink-c2:#cfc5b4;--ink-c3:#9b907f;--red:#e58a7c;--sheet:#1f1b16}
.cw{background:var(--paper);color:var(--ink-c)}
.cw .wrap{position:relative}
.cw-serif{font-family:"Instrument Serif",Georgia,serif;font-weight:400}
.cw-mono{font:500 12px "JetBrains Mono",monospace;letter-spacing:.2em;text-transform:uppercase;color:var(--red)}
.cw-hero{position:relative;overflow:hidden;padding:112px 0 84px;background:repeating-linear-gradient(var(--paper) 0 43px,var(--rule) 43px 44px)}
.cw-hero::before{content:"";position:absolute;top:0;bottom:0;left:max(24px,calc(50% - 600px));width:2px;background:var(--red);opacity:.35}
.cw-hero .crumbs,.cw-hero .crumbs a{color:var(--ink-c3)}
.cw-hero-in{display:grid;grid-template-columns:1.2fr .8fr;gap:56px;align-items:center}
.cw-hero h1{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:clamp(56px,9vw,132px);line-height:.9;letter-spacing:-.03em;margin:24px 0 26px;color:var(--ink-c)}
.cw-hero h1 em{color:var(--red)}
.cw-hero h1 .h1-kw{display:block;margin:0 0 22px;font:500 12px/1.6 "JetBrains Mono",monospace;letter-spacing:.2em;text-transform:uppercase;color:var(--red)}
.cw-habits a,.cw-qa a,.cw-prose a{color:var(--red);text-decoration:underline;text-underline-offset:3px}
.cw-caret{display:inline-block;width:.045em;height:.78em;background:var(--ink-c);margin-left:.06em;vertical-align:-.04em;animation:cwBlink 1.1s steps(1) infinite}
@keyframes cwBlink{50%{opacity:0}}
.cw-lede{font-size:clamp(17px,1.5vw,20px);line-height:1.65;color:var(--ink-c2);max-width:600px;margin:0 0 30px}
.cw-acts{display:flex;gap:12px;flex-wrap:wrap}
.cw-btn{display:inline-flex;align-items:center;gap:8px;padding:14px 22px;border-radius:999px;font:600 15px Inter,sans-serif;text-decoration:none;border:1.5px solid var(--ink-c);color:var(--ink-c);transition:transform .2s,background .2s,color .2s;min-height:48px}
.cw-btn.solid{background:var(--ink-c);color:var(--paper)}
.cw-btn:hover{transform:translateY(-2px)}
.cw-btn:not(.solid):hover{background:var(--ink-c);color:var(--paper)}
.cw-facts{display:flex;gap:28px;flex-wrap:wrap;margin:34px 0 0;padding:0;list-style:none}
.cw-facts li{display:flex;flex-direction:column}
.cw-facts b{font:400 40px/1 "Instrument Serif",Georgia,serif;color:var(--ink-c)}
.cw-facts span{font:500 11px "JetBrains Mono",monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-c3);margin-top:6px}
.cw-book{margin:0;justify-self:center;background:var(--sheet);padding:16px;box-shadow:0 34px 70px rgba(60,40,10,.22),0 0 0 1px var(--rule);transform:rotate(3deg);max-width:360px;width:100%;animation:cwFloat 8s ease-in-out infinite}
.cw-book img{display:block;width:100%;height:auto}
.cw-book figcaption{font:italic 400 19px/1.2 "Instrument Serif",Georgia,serif;color:var(--ink-c3);text-align:center;padding:12px 0 2px}
@keyframes cwFloat{0%,100%{transform:rotate(3deg) translateY(0)}50%{transform:rotate(2deg) translateY(-8px)}}
.cw-sec{padding:96px 0}
.cw-sec.alt{background:var(--paper-2)}
.cw-narrow{max-width:720px;margin:0 auto}
.cw-sec h2{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:clamp(38px,5vw,64px);line-height:1;letter-spacing:-.02em;margin:14px 0 30px;color:var(--ink-c)}
.cw-sec h2 em{color:var(--red)}
.cw-prose p{font:400 clamp(19px,1.6vw,22px)/1.75 "Instrument Serif",Georgia,serif;color:var(--ink-c2);margin:0 0 22px}
.cw-prose p:first-of-type::first-letter{float:left;font-size:5.4em;line-height:.8;padding:6px 12px 0 0;color:var(--red)}
.cw-quote{margin:64px auto 0;max-width:820px;text-align:center;padding:40px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.cw-quote p{font:italic 400 clamp(26px,3.2vw,40px)/1.25 "Instrument Serif",Georgia,serif;color:var(--ink-c);margin:0}
.cw-quote cite{display:block;margin-top:16px;font:500 12px "JetBrains Mono",monospace;letter-spacing:.16em;text-transform:uppercase;font-style:normal;color:var(--ink-c3)}
.cw-habits{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:0;border-top:1px solid var(--rule)}
.cw-habits li{padding:34px 30px 38px 0;border-bottom:1px solid var(--rule)}
.cw-habits li:not(:nth-child(3n+1)){padding-left:30px;border-left:1px solid var(--rule)}
.cw-habits .n{font:400 54px/1 "Instrument Serif",Georgia,serif;color:var(--red)}
.cw-habits h3{font:700 19px/1.3 "Plus Jakarta Sans",Inter,sans-serif;margin:14px 0 10px;color:var(--ink-c)}
.cw-habits p{margin:0;font-size:16px;line-height:1.65;color:var(--ink-c2)}
.cw-qa{display:grid;grid-template-columns:1fr 1fr;gap:56px}
.cw-qa h2{font-size:clamp(32px,3.6vw,46px)}
.cw-qa p{font-size:17px;line-height:1.75;color:var(--ink-c2);margin:0 0 16px}
.cw-note{font-size:15px!important;color:var(--ink-c3)!important;border-left:3px solid var(--red);padding-left:14px}
.cw-read{display:grid;grid-template-columns:280px 1fr;gap:36px;align-items:start}
.cw-toc{position:sticky;top:96px;max-height:calc(100vh - 120px);overflow:auto;padding-right:6px}
.cw-toc ol{list-style:none;margin:12px 0 0;padding:0;counter-reset:c}
.cw-toc li{counter-increment:c}
.cw-toc button{all:unset;box-sizing:border-box;display:grid;grid-template-columns:28px 1fr auto;gap:8px;width:100%;padding:9px 10px;border-radius:8px;cursor:pointer;font:500 14.5px/1.35 Inter,sans-serif;color:var(--ink-c2);min-height:40px;align-items:center}
.cw-toc button::before{content:counter(c,decimal-leading-zero);font:500 11px "JetBrains Mono",monospace;color:var(--ink-c3)}
.cw-toc button small{font:500 11px "JetBrains Mono",monospace;color:var(--ink-c3)}
.cw-toc button:hover,.cw-toc button:focus-visible{background:var(--paper-2);color:var(--ink-c)}
.cw-toc button.on{background:var(--ink-c);color:var(--paper)}
.cw-toc button.on::before,.cw-toc button.on small{color:var(--paper)}
.cw-desk{background:var(--sheet);border-radius:14px;box-shadow:0 30px 70px rgba(60,40,10,.16),0 0 0 1px var(--rule);overflow:hidden}
.cw-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:14px 18px;border-bottom:1px solid var(--rule)}
.cw-bar b{font:400 21px "Instrument Serif",Georgia,serif;color:var(--ink-c)}
.cw-bar div{display:flex;gap:8px}
.cw-bar a{font:600 13px Inter,sans-serif;color:var(--ink-c);text-decoration:none;padding:9px 14px;border:1px solid var(--rule);border-radius:999px;min-height:40px;display:inline-flex;align-items:center}
.cw-bar a:hover{border-color:var(--ink-c)}
.cw-frame{display:block;width:100%;height:min(88vh,1100px);border:0;background:#525659}
.cw-mobile{display:none;padding:26px;text-align:center}
.cw-mobile img{width:200px;height:auto;margin:0 auto 18px;display:block;transform:rotate(-2deg)}
.cw-credit{margin:18px 0 0;font-size:14px;line-height:1.6;color:var(--ink-c3)}
.cw-credit a{color:var(--ink-c2)}
.cw-faq details{border-bottom:1px solid var(--rule);padding:22px 0}
.cw-faq summary{cursor:pointer;list-style:none;font:400 clamp(22px,2.2vw,28px)/1.25 "Instrument Serif",Georgia,serif;color:var(--ink-c);display:flex;justify-content:space-between;gap:20px}
.cw-faq summary::-webkit-details-marker{display:none}
.cw-faq summary::after{content:"+";font-family:Inter,sans-serif;color:var(--red)}
.cw-faq details[open] summary::after{content:"\\2212"}
.cw-faq p{margin:12px 0 0;font-size:17px;line-height:1.7;color:var(--ink-c2)}
.cw-end{background:#1b1712;color:#f3ece0;padding:96px 0;text-align:center}
.cw-end h2{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:clamp(40px,6vw,76px);line-height:1;letter-spacing:-.02em;margin:0 0 20px;color:#f3ece0}
.cw-end h2 em{color:#e58a7c}
.cw-end p{max-width:600px;margin:0 auto 30px;font-size:18px;line-height:1.65;color:#cfc5b4}
.cw-end p a{color:#f3ece0}
.cw-end .cw-btn{border-color:#f3ece0;color:#f3ece0}
.cw-end .cw-btn.solid{background:#f3ece0;color:#1b1712}
.cw-end .cw-acts{justify-content:center}
@media (max-width:980px){
  .cw-hero-in{grid-template-columns:1fr}.cw-book{max-width:280px}
  .cw-habits{grid-template-columns:1fr 1fr}
  .cw-habits li,.cw-habits li:not(:nth-child(3n+1)){padding:28px 22px 30px 0;border-left:0}
  .cw-habits li:nth-child(2n){padding-left:22px;border-left:1px solid var(--rule)}
  .cw-qa{grid-template-columns:1fr;gap:20px}
  .cw-read{grid-template-columns:1fr}
  .cw-toc{position:static;max-height:none}
  .cw-toc ol{display:grid;grid-template-columns:1fr 1fr;gap:2px 10px}
}
@media (max-width:760px){
  .cw-hero{padding:96px 0 64px}.cw-hero::before{left:6px}.cw-sec{padding:68px 0}
  .cw-habits{grid-template-columns:1fr}
  .cw-habits li,.cw-habits li:nth-child(2n){padding:26px 0;border-left:0}
  .cw-toc ol{grid-template-columns:1fr}
  .cw-frame{display:none}.cw-mobile{display:block}
  .cw-facts{gap:20px}.cw-facts b{font-size:32px}
}
@media (prefers-reduced-motion:reduce){.cw-book,.cw-caret{animation:none}}
"""

JS = """
<script>
(function(){
  var desk=document.getElementById('cwDesk'),btns=document.querySelectorAll('.cw-toc button'),pdf='%s';
  function go(p,b){
    btns.forEach(function(x){x.classList.toggle('on',x===b)});
    if(window.matchMedia('(max-width:760px)').matches){window.open(pdf+'#page='+p,'_blank','noopener');return}
    var old=document.getElementById('cwFrame'),f=document.createElement('iframe');
    f.id='cwFrame';f.className='cw-frame';f.title=old.title;f.src=pdf+'#page='+p+'&view=FitH';
    old.replaceWith(f);
    desk.scrollIntoView({behavior:'smooth',block:'start'});
  }
  btns.forEach(function(b){b.addEventListener('click',function(){go(b.getAttribute('data-p'),b)})});
})();
</script>""" % PDF


def main_html():
    toc = "".join(f'<li><button type="button" data-p="{p}">{esc(t)}<small>p.{p}</small></button></li>' for t, p in CHAPTERS)
    habits = "".join(f'<li><span class="n">{i:02d}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for i, (t, d) in enumerate(HABITS, 1))
    faq = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    return f"""<main id="main" class="cw">

<header class="cw-hero">
  <div class="wrap cw-hero-in">
    <div>
      <div class="crumbs"><a href="/">Home</a> / Copywriting</div>
      <h1><span class="h1-kw">Copywriting: Write Well, Plus a Free Swipe File</span> Write it like <em>it matters.</em><span class="cw-caret" aria-hidden="true"></span></h1>
      <p class="cw-lede">Good copy is a quiet kindness. It respects the reader&rsquo;s time, says one true thing clearly and makes the next step obvious. This page is a small tribute to that craft, with a free swipe file of more than 2,000 lines for the days the blank page wins.</p>
      <div class="cw-acts">
        <a class="cw-btn solid" href="#read">Read the swipe file &darr;</a>
        <a class="cw-btn" href="{PDF}" download data-track="download_swipe_files">Download the PDF</a>
      </div>
      <ul class="cw-facts">
        <li><b>205</b><span>Pages</span></li>
        <li><b>20</b><span>Chapters</span></li>
        <li><b>2,000+</b><span>Swipes</span></li>
        <li><b>&#8377;0</b><span>Free forever</span></li>
      </ul>
    </div>
    <figure class="cw-book">
      <img src="{BOOK}" alt="Cover of Swipe Files for the Lazy Copywriter, a free ebook from FreelanceWriting.com" width="486" height="605" fetchpriority="high" decoding="async">
      <figcaption>Swipe Files for the Lazy Copywriter</figcaption>
    </figure>
  </div>
</header>

<section class="cw-sec">
  <div class="wrap cw-narrow">
    <p class="cw-mono">An ode</p>
    <h2>In praise of the <em>well made sentence</em></h2>
    <div class="cw-prose">
      <p>Every piece of writing is a promise. The headline promises that the first line is worth reading. The first line promises the second. A good writer keeps that chain of small promises unbroken until the reader has what they came for, and then has the grace to stop.</p>
      <p>Writing well is not decoration. It is thinking made visible. When a sentence is muddy, the idea behind it usually is too. When it is clear, the reader feels respected, and respect is what turns a stranger into a customer, a subscriber or a friend.</p>
      <p>Copywriting is the most honest test of the craft, because it is measured. A line either earns the click, the reply or the sale, or it does not. That pressure teaches you the hardest lesson in writing: to cut the word you love for the word that works.</p>
    </div>
  </div>
  <blockquote class="cw-quote wrap">
    <p>&ldquo;I have made this letter longer than usual, only because I have not had the time to make it shorter.&rdquo;</p>
    <cite>Blaise Pascal, 1657</cite>
  </blockquote>
</section>

<section class="cw-sec alt">
  <div class="wrap">
    <p class="cw-mono">The craft</p>
    <h2>Six habits of people <em>who write well</em></h2>
    <ol class="cw-habits">{habits}</ol>
  </div>
</section>

<section class="cw-sec">
  <div class="wrap cw-qa">
    <div>
      <p class="cw-mono">The tool</p>
      <h2>What is a swipe file?</h2>
      <p>A swipe file is a collection of proven lines, such as headlines, openings, guarantees, subject lines and closing notes, that writers keep to study and borrow structure from. Ad writers have kept them for a century, clipping magazine ads into folders.</p>
      <p>It is not a shortcut around thinking. It is a library of patterns that already worked on real readers, kept within reach for the moment your own words run dry.</p>
    </div>
    <div>
      <p class="cw-mono">The method</p>
      <h2>How do you use one without sounding like everyone else?</h2>
      <p>Borrow the shape, never the sentence. Take a pattern like &ldquo;How to [result] in [time]&rdquo; and fill it with your reader&rsquo;s actual words from sales calls, reviews and support tickets. Then read it aloud. If it sounds like an ad, rewrite it until it sounds like a person.</p>
      <p class="cw-note">This collection dates from 2012 and some lines are loud by today&rsquo;s standards. Treat them as raw material, and turn the volume down.</p>
    </div>
  </div>
</section>

<section class="cw-sec alt" id="read">
  <div class="wrap">
    <p class="cw-mono">Read it here</p>
    <h2>The swipe file, <em>all 205 pages</em></h2>
    <div class="cw-read">
      <div class="cw-toc" role="navigation" aria-label="Chapters of the swipe file">
        <p class="cw-mono" style="color:var(--ink-c3)">Jump to a chapter</p>
        <ol>{toc}</ol>
      </div>
      <div>
        <div class="cw-desk" id="cwDesk">
          <div class="cw-bar"><b>Swipe Files for the Lazy Copywriter</b><div><a href="{PDF}" target="_blank" rel="noopener">Open in new tab</a><a href="{PDF}" download data-track="download_swipe_files">Download</a></div></div>
          <iframe id="cwFrame" class="cw-frame" src="{PDF}#view=FitH" title="Swipe Files for the Lazy Copywriter, PDF" loading="lazy"></iframe>
          <div class="cw-mobile">
            <img src="{BOOK}" alt="Cover of the swipe file ebook" width="486" height="605" loading="lazy" decoding="async">
            <div class="cw-acts" style="justify-content:center"><a class="cw-btn solid" href="{PDF}" target="_blank" rel="noopener">Open the PDF</a><a class="cw-btn" href="{PDF}" download>Download</a></div>
          </div>
        </div>
        <p class="cw-credit">Swipe Files for the Lazy Copywriter is a free ebook published by <a href="https://www.freelancewriting.com/" target="_blank" rel="noopener">FreelanceWriting.com</a>, cover design by Brian Scott. It is shared here unaltered, as its copyright notice allows. All credit for the swipes belongs to its authors. More free PDFs live on my <a href="/downloads">downloads page</a>.</p>
      </div>
    </div>
  </div>
</section>

<section class="cw-sec">
  <div class="wrap cw-narrow cw-faq">
    <p class="cw-mono">Questions</p>
    <h2>Before you start <em>swiping</em></h2>
    {faq}
  </div>
</section>

<section class="cw-end">
  <div class="wrap">
    <h2>The best copy sounds like <em>a person who cares.</em></h2>
    <p>If you want B2B copy and content your sales team actually sends, see <a href="/content-in-a-box">Content in a box</a>, or read more of my <a href="/writing">writing</a> first.</p>
    <div class="cw-acts"><a class="cw-btn solid" href="/schedule-meeting" data-track="strategy_meeting_click">Book a free 30 minute call</a><a class="cw-btn" href="/content-in-a-box">See Content in a box</a></div>
  </div>
</section>

</main>"""


def ld(person):
    g = [
        person,
        {"@type": "WebPage", "@id": f"{URL}#webpage", "url": URL, "name": TITLE, "description": DESC,
         "isPartOf": {"@id": "https://syedcreates.com/#website"}, "author": {"@id": "https://syedcreates.com/#person"},
         "datePublished": PUB, "dateModified": MOD, "inLanguage": "en-IN", "primaryImageOfPage": OG},
        {"@type": "Article", "@id": f"{URL}#article", "headline": "Write it like it matters: a tribute to writing well, plus a free swipe file",
         "description": DESC, "url": URL, "image": OG,
         "author": {"@type": "Person", "@id": "https://syedcreates.com/#person", "name": "Syed Hadi", "url": "https://syedcreates.com/about"},
         "publisher": {"@type": "Person", "@id": "https://syedcreates.com/#person", "name": "Syed Hadi", "url": "https://syedcreates.com/"},
         "datePublished": PUB, "dateModified": MOD, "inLanguage": "en-IN", "mainEntityOfPage": {"@id": f"{URL}#webpage"},
         "about": [{"@type": "Thing", "name": "Copywriting"}, {"@id": f"{URL}#book"}], "keywords": "copywriting, swipe file, copywriting tips, headlines"},
        {"@type": "Book", "@id": f"{URL}#book", "name": "Swipe Files for the Lazy Copywriter", "bookFormat": "https://schema.org/EBook",
         "numberOfPages": 205, "isAccessibleForFree": True, "inLanguage": "en",
         "publisher": {"@type": "Organization", "name": "FreelanceWriting.com", "url": "https://www.freelancewriting.com/"},
         "url": f"https://syedcreates.com{PDF}", "image": f"https://syedcreates.com{BOOK}"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Copywriting", "item": URL}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))


def build():
    shared_head, nav, foot, person = shell()
    t, d = esc(TITLE), esc(DESC)
    head = f"""<!doctype html>
<html lang="en" data-theme="light" data-beasties-container>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>try{{if(localStorage.getItem('sh_theme')==='dark')document.documentElement.setAttribute('data-theme','dark')}}catch(e){{}}</script>
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{URL}">
<link rel="alternate" type="application/rss+xml" title="Syed Hadi, latest articles" href="https://syedcreates.com/feed.xml">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="Syed Hadi">
<meta name="theme-color" content="#1b1712">
<meta property="og:type" content="article">
<meta property="article:published_time" content="{PUB}">
<meta property="article:modified_time" content="{MOD}">
<meta property="article:author" content="https://syedcreates.com/about">
<meta property="og:site_name" content="Syed Hadi">
<meta property="og:locale" content="en_IN">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{OG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Write it like it matters. A free copywriting swipe file on syedcreates.com">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{OG}">
<script type="application/ld+json">{ld(person)}</script>
{shared_head}
<style>{CSS}</style>
</head>
<body data-page="{SLUG}">
"""
    html = head + nav + main_html() + "\n\n" + foot + JS + "\n</body>\n</html>\n"
    (SITE / f"{SLUG}.html").write_text(html, encoding="utf-8")
    print(f"wrote site/{SLUG}.html ({len(html)//1024} KB)")


if __name__ == "__main__":
    build()
