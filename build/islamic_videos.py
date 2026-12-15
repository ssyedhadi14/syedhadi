#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-15
Purpose: Shia lecture videos for the sacred month pages (/rajab, /shaban, /ramadhan), six per page, and the HTML for
         the "Lectures to watch" section. Imported by build/rajab_page.py and build/sacred_months_page.py.
         Every video id was checked on 2026-12-15 against YouTube's oEmbed endpoint (exists, embedding allowed);
         titles and channels below are as YouTube lists them, shortened. Cards use the site's yt-card component
         (site/assets/site.css): a thumbnail first, the YouTube player (youtube-nocookie.com) only after a tap,
         handled in site/assets/rajab.js and site/assets/month-tracker.js.
Owner: Syed Hadi (syedcreates.com)
Usage: from islamic_videos import videos_section; videos_section("shaban", "Sha'ban")
       To swap a video, change its id here, check it plays at https://www.youtube.com/watch?v=<id>, then rebuild the page.
"""
import html

# (id, speaker, title, length, one line in our own words)
VIDEOS = {
    "rajab": [
        ("ZjeojVwLXyk", "Sheikh Dr Mohammad Ali Shomali", "The significance of Rajab and the dua Ya Man Arjuhu", "24 min",
         "Why Rajab matters, and a close reading of the daily dua of the month."),
        ("qJKmDfavzLQ", "Sayed Ali Abbas Razawi", "Mysteries of Rajab: where are the Rajabiyyun?", "43 min",
         "A 2026 talk on the Rajabiyyun, the people of Rajab."),
        ("gwbO5888krk", "Maulana Syed Muhammad Rizvi", "Significance of Rajab: events and rituals", "27 min",
         "The events of the month and its recommended acts, from the Jaffari Community Centre."),
        ("n_6tJmzSR8Q", "Sheikh Dr Mohammad Ali Shomali", "The importance of the month of Rajab", "45 min",
         "A talk given at the shrine of Lady Masumah on the place of Rajab among the months."),
        ("L1-KgEjJUSA", "Thaqlain", "Fasting during Rajab: benefits, laws and impacts", "6 min",
         "A short explainer on fasting in Rajab."),
        ("8-b4Dbdj4cM", "Thaqlain", "Rajab: secrets and importance of the sacred month", "6 min",
         "A short introduction to the month and why it is sacred."),
    ],
    "shaban": [
        ("eCbBrji34GM", "Imam Hassan Al-Qazwini", "Sha'ban, the month of the Prophet", "38 min",
         "A Friday sermon at the Islamic Institute of America on the Prophet's own month."),
        ("rrZmU_rDmQs", "Sheikh Dr Mohammad Ali Shomali", "Reflections on Munajat Sha'baniyya", "36 min",
         "On the whispered prayer of Sha'ban, recorded at the shrine of Lady Masumah."),
        ("_4Z53X3BKtQ", "Sayed Ammar Nakshawani", "Biography of Imam Muhammad al-Mahdi", "56 min",
         "The life of the twelfth Imam, born on the 15th of Sha'ban."),
        ("u0swDj-Guz8", "Sayed Mohammed Baqer Al-Qazwini", "Imam al-Mahdi in the Quran", "57 min",
         "From the Noor of Sha'ban series of lectures."),
        ("DpCTPRA-Pv4", "Sayed Saleh Al-Qazwini", "Who is Imam al-Mahdi, really?", "26 min",
         "An introduction to the Imam of our time."),
        ("cvXSTiFU5_A", "Hajj Hassanain Rajabali", "The 15th of Sha'ban", "75 min",
         "A talk for the night of the 15th, recorded at the Afghan Canadian Islamic Community."),
    ],
    "ramadhan": [
        ("udO_UnmyUoc", "Sayed Hadi Al-Qazwini", "The Prophet welcomes Ramadan", "30 min",
         "A Friday sermon on the Prophet's sermon welcoming the month."),
        ("OUY93qmMNm0", "Maulana Syed Muhammad Rizvi", "The Prophet's sermon on Ramadan", "22 min",
         "A talk on the same sermon, from the Jaffari Community Centre."),
        ("F1IJP7iN9jE", "Sayed Ammar Nakshawani", "Laylat al-Qadr: what did the Ahl al-Bayt do?", "54 min",
         "How the Prophet's family spent the Nights of Qadr."),
        ("9FrjCpzIq6g", "Sayed Saleh Al-Qazwini", "Laylat al-Qadr: the manifestation of God's mercy", "29 min",
         "A Ramadan 2020 talk on the meaning of the Night of Qadr."),
        ("7MHYMkG_cxQ", "Maulana Syed Muhammad Rizvi", "Ali in his own words", "44 min",
         "A lecture for the 19th night, when Imam Ali was struck."),
        ("aiG_q-YcUNo", "Sayed Ammar Nakshawani", "Imam Ali ibn Abi Talib", "86 min",
         "A lecture from the 21st of Ramadan, the day of Imam Ali's martyrdom."),
    ],
}

PLAY = '<span class="yt-play" aria-hidden="true"><span><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></span>'


def esc(s):
    return html.escape(s, quote=True)


def videos_section(slug, month_name, alt=False):
    vids = VIDEOS[slug]
    assert len(vids) == 6 and len({v[0] for v in vids}) == 6, slug
    cards = []
    for vid, who, title, length, line in vids:
        cards.append(
            f'<article class="yt-card mt-vid"><div class="yt-frame" data-id="{vid}" data-title="{esc(title)}" role="button" tabindex="0" '
            f'aria-label="Play: {esc(title)}, {esc(who)}, {length}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">{PLAY}'
            f'<span class="mt-len">{length}</span></div>'
            f'<div class="yt-body"><small>{esc(who)}</small><b>{esc(title)}</b><p>{esc(line)}</p>'
            f'<a class="mt-ytlink" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">Watch on YouTube</a></div></article>')
    return (
        f'<section class="bx-sec rj-sec{" rj-alt" if alt else ""}" id="lectures"><div class="wrap">'
        f'<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">Lectures to watch</span>'
        f'<h2 class="display">Six Shia lectures on <span class="t6">{esc(month_name)}</span></h2>'
        f'<p class="rj-sub">Talks by Shia scholars and speakers on the month, its nights and the Ahl al-Bayt. Each one plays here when '
        f'you tap it, and only then loads from YouTube. The views in each talk are the speaker\'s own.</p></div>'
        f'<div class="yt-grid">{"".join(cards)}</div></div></section>\n')
