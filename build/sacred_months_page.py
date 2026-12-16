#!/usr/bin/env python3
"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-15
Purpose: Builds site/shaban.html and site/ramadhan.html, landing pages for the months of Sha'ban and Ramadan.
         Each page has a daily amaal tracker (counters and tick boxes, a 30 day view, special nights), then the
         5W1H of the month (what, why, when, where, who, how), its benefits, sayings of the Prophet and the Ahl
         al-Bayt, the daily amaal, the special days and an FAQ. Content follows the duas.org amaal packs (from
         Mafatih al-Jinan), with WikiShia and al-islam.org for background. Progress is saved in the browser and,
         after an optional Google sign-in, synced to the reader's account (site/assets/month-tracker.js, routes
         "shaban" and "ramadhan" in functions/api/ielts/[[path]].js, whose MONTH_MAX must match the item targets
         here; the build checks this). Head, nav and footer come from site/pr-points-calculator.html.
Owner: Syed Hadi (syedcreates.com)
Usage: python3 build/sacred_months_page.py && python3 build/llms_build.py && python3 build/audit_seo_geo.py
"""
import html
import json
import os
import re

from islamic_videos import videos_section  # build/islamic_videos.py: six Shia lectures per month

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DATE = "2026-12-15"
DATE_H = "15 Dec 2026"
V = "20261215c"
SALAWAT_AR = "اللَّهُمَّ صَلِّ عَلَىٰ مُحَمَّدٍ وَآلِ مُحَمَّدٍ"
SALAWAT_TR = "Allāhumma ṣalli ʿalā Muḥammadin wa āli Muḥammad."
SALAWAT_EN = "O Allah, send blessings on Muhammad and the family of Muhammad."


def esc(s):
    return html.escape(s, quote=True)


def words(s):
    return len(s.split())


def it(id, label, target, ar=None, tr="", en="", **kw):
    d = {"id": id, "label": label, "target": target, "ar": ar or [], "tr": tr, "en": en}
    d.update(kw)
    return d


DUAS = "https://www.duas.org/"

# ============================================================== SHA'BAN
SHABAN = {
    "slug": "shaban", "route": "shaban", "month": 8, "name": "Sha'ban", "fallbackYear": 1448, "fallbackStart": [2027, 1, 9],
    "title": "Sha'ban Amaal Guide and Daily Tracker, 1448 AH",
    "desc": ("Sha'ban explained: what, why, when and how, sayings of the Prophet and Imams, the night of the 15th, "
             "and a daily amaal tracker that saves your progress."),
    "h1": "The month of Sha'ban", "h1b": "the Prophet's month, day by day",
    "kick": ["The Prophet's month", "Forgiveness", "Night of the 15th"],
    "lede": ("Sha'ban is the eighth month of the Islamic year, the month the Prophet called his own and the bridge "
             "between Rajab and Ramadan. This page explains the month, gathers what the Prophet and his family taught "
             "about it, and gives you a daily tracker for its amaal. Tick off each act, count your istighfar, and your "
             "progress is saved as you go."),
    "facts": [("Begins about 9 Jan 2027", "1 Sha'ban 1448, Umm al-Qura"), ("Night of the 15th", "Evening of 22 Jan 2027"),
              ("Ramadan follows", "About 8 Feb 2027")],
    "og_alt": "Sha'ban amaal guide and daily tracker",
    "items": [
        it("istighfar", "Seeking forgiveness", 70, ["أَسْتَغْفِرُ اللَّهَ وَأَسْأَلُهُ التَّوْبَةَ"],
           "Astaghfirullāha wa asʾaluhut-tawbah.", "I seek forgiveness from Allah and ask Him to accept my repentance.", num="1"),
        it("istighfar2", "Forgiveness by His names", 70,
           ["أَسْتَغْفِرُ اللَّهَ الَّذِي لَا إِلٰهَ إِلَّا هُوَ الرَّحْمٰنُ الرَّحِيمُ الْحَيُّ الْقَيُّومُ وَأَتُوبُ إِلَيْهِ"],
           "Astaghfirullāhal-ladhī lā ilāha illā huwar-Raḥmānur-Raḥīmul-Ḥayyul-Qayyūmu wa atūbu ilayh.",
           "I seek forgiveness from Allah, there is no god but He, the Most Compassionate, the Most Merciful, the Living, "
           "the Self-Subsisting, and I turn to Him.", num="2"),
        it("tahlil", "Pure declaration of faith", 34,
           ["لَا إِلٰهَ إِلَّا اللَّهُ وَلَا نَعْبُدُ إِلَّا إِيَّاهُ مُخْلِصِينَ لَهُ الدِّينَ وَلَوْ كَرِهَ الْمُشْرِكُونَ"],
           "Lā ilāha illallāhu wa lā naʿbudu illā iyyāhu mukhliṣīna lahud-dīna wa law karihal-mushrikūn.",
           "There is no god but Allah, and we worship none but Him, sincere in our faith in Him, even if the polytheists "
           "dislike it. The month's goal is 1,000; 34 a day gets you there.", num="3"),
        it("salawat", "Salawat on the Prophet and his family", 100, [SALAWAT_AR], SALAWAT_TR,
           SALAWAT_EN + " Sending abundant salawat is one of the acts of this month; 100 a day is our suggestion.", num="4", suggested=True),
        it("shabaniyya", "Salawat Sha'baniyya", 1, tr="", en=("The long salawat that Imam Zayn al-Abidin recited every day "
           "of Sha'ban at noon. It takes about five minutes."), num="5", when="At noon", doLabel="Mark as recited"),
        it("munajat", "Munajat Sha'baniyya", 1, en=("The whispered prayer of Sha'ban, recited by Imam Ali and the Imams after "
           "him. Read it at any time in the month, slowly."), num="6", doLabel="Mark as recited"),
        it("fast", "Recommended fast", 1, en=("Fast today if you can. Any days fasted in Sha'ban carry great reward, and "
           "the 15th is especially recommended."), num="7", doLabel="I fasted today"),
        it("sadaqa", "Charity", 1, en="Give something, however small, even a kind word or a meal shared. It counts in this month.",
           num="8", doLabel="I gave today"),
        it("thursday", "Thursday prayer of Sha'ban", 1, en=("Two rak'ahs. In each, Surah al-Hamd once and Surah al-Tawhid "
           "100 times, then 100 salawat after the prayer."), num="9", weekday=4, tag="Thursday prayer", when="Thursdays",
           doLabel="Mark as prayed"),
        it("ghusl", "Ghusl for the night of the 15th", 1, en="A recommended bath before the night of the 15th begins at sunset.",
           num="10", days=[14], tag="Tonight is the night of the 15th", when="Tonight", doLabel="Mark as done"),
        it("ziyarat", "Ziyarat of Imam Husayn", 1, en=("The most emphasised act of the night of the 15th. Recite it from "
           "wherever you are, facing toward Karbala."), num="11", days=[14], tag="Tonight is the night of the 15th",
           when="Tonight", doLabel="Mark as recited"),
        it("kumayl", "Dua Kumayl", 1, en=("Imam Ali taught this supplication to Kumayl ibn Ziyad after speaking about the "
           "night of the 15th. Recite it tonight."), num="12", days=[14], tag="Tonight is the night of the 15th",
           when="Tonight", doLabel="Mark as recited"),
        it("tasbih", "Tasbih and night prayers", 1, ["سُبْحَانَ اللَّهِ وَالْحَمْدُ لِلَّهِ وَلَا إِلٰهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ"],
           "Subḥānallāhi wal-ḥamdu lillāhi wa lā ilāha illallāhu wallāhu akbar.",
           "Say each phrase 100 times tonight, and pray Salat Ja'far al-Tayyar if you can. Keep the night awake in worship.",
           num="13", days=[14], tag="Tonight is the night of the 15th", when="Tonight", doLabel="Mark as done"),
    ],
    "marks": {3: "Birth of Imam Husayn", 4: "Birth of Abbas ibn Ali", 5: "Birth of Imam Zayn al-Abidin",
              11: "Birth of Ali al-Akbar", 15: "Birth of Imam al-Mahdi"},
    "w6": [
        ("What", "What is Sha'ban?", ["Sha'ban is the eighth month of the Islamic lunar calendar, after Rajab and before Ramadan. "
          "The Prophet called it his own month. It holds the births of Imam Husayn, Abbas, Imam Zayn al-Abidin, Ali al-Akbar "
          "and Imam al-Mahdi, and the night of the 15th, one of the greatest nights of the year."]),
        ("Why", "Why does it matter?", ["Imam Ali explained the name: in this month good things branch out (yatasha''abu) for "
          "the believers. It is a month of forgiveness and a time to get ready for Ramadan, so the fast and the night prayers "
          "of the next month do not arrive on a cold heart."]),
        ("When", "When is it?", ["Sha'ban 1448 is expected to begin around 9 January 2027 by the Umm al-Qura calendar and to "
          "end around 7 February. The night of the 15th falls on the evening of about 22 January. Local moon sighting can "
          "move every date by a day or two."]),
        ("Where", "Where are its acts done?", ["Anywhere: at home, at work, in the mosque. Many gather in mosques and "
          "imambargahs on the night of the 15th, and great crowds go to Karbala for the ziyarat of Imam Husayn. If you cannot "
          "go, the ziyarat is recited from home."]),
        ("Who", "Who is it for?", ["Every believer. Its acts are recommended, not obligatory, so take what you can carry. "
          "Children can join with a few salawat, and the old or unwell can keep the dhikr even when fasting is too hard."]),
        ("How", "How do I observe it?", ["Daily istighfar and salawat, the noon Salawat Sha'baniyya, some recommended fasts, "
          "charity, and a full night of worship on the 15th. The tracker on this page lays it out day by day."]),
    ],
    "sayings": [
        ("Sha'ban is my month, Rajab is the month of Allah, and Ramadan is the month of my community.", "The Prophet Muhammad", "Mafatih al-Jinan"),
        ("On the night of the 15th of Sha'ban, Allah decides matters of provision, life and death, and the welfare of people.",
         "The Prophet Muhammad", "duas.org, amaal of the 15th night"),
        ("Whoever stays awake in worship on the night of Eid and the middle night of Sha'ban, his heart will not die on the day hearts die.",
         "The Prophet Muhammad", "duas.org, amaal of the 15th night"),
        ("The month is called Sha'ban because in it good things branch out and spread for the believers.", "Imam Ali ibn Abi Talib", "Mafatih al-Jinan"),
        ("Asked about the night of the middle of Sha'ban, he said it is the most excellent night after the Night of Qadr, a night "
         "in which Allah grants His servants His grace and forgives them by His bounty.", "Imam Muhammad al-Baqir", "Mafatih al-Jinan"),
        ("He would recite Salawat Sha'baniyya at the time of noon on every day of Sha'ban and on the night of the 15th.",
         "Practice of Imam Ali Zayn al-Abidin", "Mafatih al-Jinan"),
        ("Seeking forgiveness seventy times each day of Sha'ban was taught by the Imam as an act of great reward.",
         "Imam Ja'far al-Sadiq", "Thawab al-A'mal, in Mafatih al-Jinan"),
        ("Munajat Sha'baniyya was recited by the Commander of the Faithful and the Imams after him in this month.",
         "Imam Ali and the Imams after him", "Ibn Khalawayh, in Mafatih al-Jinan"),
    ],
    "benefits": [
        ("Forgiveness", "daily istighfar wipes the slate before Ramadan."),
        ("A heart made ready", "Ramadan's fasts and nights land on a prepared heart."),
        ("The Prophet's love", "honouring his month is honouring him."),
        ("A night of decree", "the 15th is when the year's provision is apportioned."),
        ("Closeness to the Imam of our time", "his birthday falls on the 15th."),
        ("A habit that lasts", "small daily acts outlive one big night."),
    ],
    "amal": [
        ("Seek forgiveness, 70 + 70", "Two short istighfar formulas, 70 times each. Spread them through the day."),
        ("The pure declaration, toward 1,000", "La ilaha illallah wa la na'budu illa iyyah. 34 a day reaches 1,000 in the month."),
        ("Salawat Sha'baniyya at noon", "As Imam Zayn al-Abidin did, at the time of the noon prayer."),
        ("Abundant salawat", "Send blessings on the Prophet and his family as often as you can."),
        ("Munajat Sha'baniyya", "Read it at least once this month; many read it weekly or daily."),
        ("Fast what you can", "Even a few days. Thursdays, the 15th and the last days are popular choices."),
        ("Give charity", "Narrations say even half a date given in Sha'ban is a shield from the Fire."),
        ("The night of the 15th", "Ghusl, ziyarat of Imam Husayn, Dua Kumayl, 100 of each tasbih and Salat Ja'far."),
    ],
    "days": [
        (3, "3 Sha'ban", "Birth of Imam Husayn", "Celebrate with salawat and recite the dua of the 3rd of Sha'ban. Fasting this day is recommended."),
        (4, "4 Sha'ban", "Birth of Abbas ibn Ali", "The standard bearer of Karbala, known for his loyalty to his brother Imam Husayn."),
        (5, "5 Sha'ban", "Birth of Imam Zayn al-Abidin", "The fourth Imam, author of al-Sahifa al-Sajjadiyya and of the noon Salawat Sha'baniyya."),
        (11, "11 Sha'ban", "Birth of Ali al-Akbar", "The son of Imam Husayn who most resembled the Prophet in looks and speech."),
        (15, "Night of 15 Sha'ban", "Night of Bara'a and birth of Imam al-Mahdi", "Keep the night awake. Ghusl, ziyarat of Imam Husayn, "
         "Dua Kumayl, Salat Ja'far and the tasbihat. Fast the next day if you can."),
        (29, "Last days", "Preparing for Ramadan", "Ask Allah to forgive what is left of the month, and listen to the Prophet's sermon welcoming Ramadan."),
    ],
    "faq": [
        ("When does Sha'ban 1448 start?",
         "By the Umm al-Qura calendar, 1 Sha'ban 1448 falls on about 9 January 2027 and the month ends around 7 February. "
         "Many communities begin a day later after sighting the new moon. Choose your own first day in the tracker settings "
         "and every date on the page moves with it."),
        ("What is the night of the 15th of Sha'ban?",
         "It is the night between the 14th and 15th, also called the night of Bara'a. The Prophet said that Allah decides "
         "provision, life and death on it, and Imam al-Baqir called it the best night after Laylat al-Qadr. It is also the "
         "birth night of Imam al-Mahdi, so it is spent in prayer and celebration."),
        ("Is fasting in Sha'ban obligatory?",
         "No. Fasting in Sha'ban is recommended, not obligatory, and you may fast as many or as few days as you are able. "
         "If you have missed Ramadan fasts to make up, ask your marja whether to make those up first, since a recommended "
         "fast is not valid for someone who still owes one."),
        ("What is Salawat Sha'baniyya?",
         "It is a long salawat on the Prophet and his family that Imam Zayn al-Abidin recited at noon on every day of Sha'ban "
         "and on the night of the 15th. It asks Allah to bless the family of the Prophet and to help us follow them. Full text "
         "is in Mafatih al-Jinan and on duas.org."),
        ("Is my progress saved if I close the page?",
         "Yes. Every tap and tick is saved in your browser at once, so you can close the tab and return on the same device. "
         "Sign in with Google to keep it on your phone and laptop too. Your Sha'ban record is separate from your Rajab and "
         "Ramadan trackers."),
    ],
    "sources": [
        ("15th Sha'ban amaal and duas (duas.org)", DUAS + "15shaban.htm"),
        ("Amaal for the night of 15th Sha'ban, PDF (duas.org)", DUAS + "pdfs/Night%20of%2015th%20Shaban%20Amaal%20-%20duas.org.pdf"),
        ("The month of Sha'ban, PDF (duas.org)", DUAS + "downloads/Month_of_Shaban.pdf"),
        ("Sha'ban (WikiShia)", "https://en.wikishia.net/view/Sha%27ban"),
        ("Mafatih al-Jinan, acts of Sha'ban (al-islam.org)", "https://www.al-islam.org/mafatih-al-jinan-shaykh-abbas-al-qummi"),
    ],
    "steps": [
        ("Set your first day", "Check the date your community began Sha'ban and choose it in the settings beside the tracker."),
        ("Do the daily set", "Count the istighfar and the declaration of faith, then tick the acts you did."),
        ("Watch for the dots", "Orange dots mark the births and the night of the 15th. Extra acts appear on those days."),
        ("Come back tomorrow", "Your progress saves on every tap. Open any past day from the month view to catch up."),
    ],
}

# ============================================================== RAMADAN
QADR = [18, 20, 22]
RAMADHAN = {
    "slug": "ramadhan", "route": "ramadhan", "month": 9, "name": "Ramadan", "fallbackYear": 1448, "fallbackStart": [2027, 2, 8],
    "title": "Ramadan Amaal Guide and Daily Tracker, 1448 AH",
    "desc": ("Ramadan explained: what, why, when and how, sayings of the Prophet and Imams, the Nights of Qadr, and a "
             "daily amaal tracker that saves your progress."),
    "h1": "The month of Ramadan", "h1b": "the guests of Allah, day by day",
    "kick": ["Fasting", "The Quran", "Nights of Qadr"],
    "lede": ("Ramadan is the ninth month of the Islamic year, the month of the obligatory fast and the month in which the "
             "Quran was revealed. This page explains the month, gathers what the Prophet and his family taught about it, "
             "and gives you a daily tracker for its amaal: the fast, the five prayers, a juz of Quran, the duas of each day "
             "and the Nights of Qadr. Your progress is saved as you go."),
    "facts": [("Begins about 8 Feb 2027", "1 Ramadan 1448, Umm al-Qura"), ("Nights of Qadr", "Eves of the 19th, 21st, 23rd"),
              ("Eid al-Fitr", "About 9 Mar 2027")],
    "og_alt": "Ramadan amaal guide and daily tracker",
    "items": [
        it("fast", "The fast", 1, en="Your obligatory fast from dawn to maghrib, kept with the stomach, the eyes, the tongue and the heart.",
           num="1", doLabel="I fasted today"),
        it("salah", "Five daily prayers", 5, en="Fajr, Zuhr, Asr, Maghrib and Isha. Tap once for each prayer, ideally at its first time.", num="2"),
        it("afterprayer", "Dua after each obligatory prayer", 5, ["يَا عَلِيُّ يَا عَظِيمُ يَا غَفُورُ يَا رَحِيمُ"],
           "Yā ʿAliyyu yā ʿAẓīmu yā Ghafūru yā Raḥīm.",
           "O High, O Great, O Forgiving, O Merciful. The opening of the dua after every prayer in Ramadan; recite it in full, "
           "or the dua Allahumma-rzuqni hajja baytik.", num="3"),
        it("quran", "One juz of Quran", 1, en=("Read one juz a day and you finish the whole Quran in the month. The Prophet said "
           "one verse in Ramadan is like a full reading in other months."), num="4", doLabel="Juz read"),
        it("dayDua", "Dua of the day", 1, en="Each of the 30 days has its own short dua. Recite today's one; it takes a minute.",
           num="5", doLabel="Mark as recited"),
        it("iftitah", "Dua al-Iftitah", 1, en=("Recited every night of Ramadan, taught by the twelfth Imam through his deputy. "
           "Read it after Isha or before sleeping."), num="6", when="Night", doLabel="Mark as recited"),
        it("sahar", "Sahar dua: Abu Hamza or al-Baha", 1, en=("At suhoor, recite Dua Abu Hamza al-Thumali, taught by Imam Zayn "
           "al-Abidin, or Dua al-Baha, which Imam al-Ridha said was Imam al-Baqir's."), num="7", when="Suhoor", doLabel="Mark as recited"),
        it("qadr", "Surah al-Qadr at suhoor and iftar", 2, ["إِنَّا أَنْزَلْنَاهُ فِي لَيْلَةِ الْقَدْرِ"], "Innā anzalnāhu fī laylatil-qadr.",
           "Recite the surah once at suhoor and once at iftar. Tap once for each.", num="8"),
        it("istighfar", "Seeking forgiveness", 70, ["أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ"], "Astaghfirullāha wa atūbu ilayh.",
           "I seek forgiveness from Allah and turn to Him. 70 a day is our suggestion.", num="9", suggested=True),
        it("salawat", "Salawat", 100, [SALAWAT_AR], SALAWAT_TR,
           SALAWAT_EN + " The Prophet said whoever sends salawat often in Ramadan will find his scale heavy. 100 a day is our suggestion.",
           num="10", suggested=True),
        it("feed", "Feed a fasting person or give charity", 1, en=("The Prophet promised the reward of a whole fast to whoever "
           "opens someone's fast, even with a date or a sip of water."), num="11", doLabel="I gave today"),
        it("iftar", "Iftar dua", 1, ["اللَّهُمَّ لَكَ صُمْتُ وَعَلَىٰ رِزْقِكَ أَفْطَرْتُ وَعَلَيْكَ تَوَكَّلْتُ"],
           "Allāhumma laka ṣumtu wa ʿalā rizqika afṭartu wa ʿalayka tawakkalt.",
           "O Allah, for You I fasted, with Your provision I break my fast, and in You I trust.", num="12", when="Iftar",
           doLabel="Mark as recited"),
        it("q_ghusl", "Ghusl for the Night of Qadr", 1, en="A recommended bath, ideally near sunset, before the night begins.",
           num="13", days=QADR, tag="Tonight is a Night of Qadr", when="Qadr night", doLabel="Mark as done"),
        it("q_salah", "Two rak'ahs and 70 istighfar", 1, en=("In each rak'ah, Surah al-Hamd once and Surah al-Tawhid seven "
           "times. Afterwards say astaghfirullaha wa atubu ilayh 70 times."), num="14", days=QADR,
           tag="Tonight is a Night of Qadr", when="Qadr night", doLabel="Mark as prayed"),
        it("q_quran", "The Quran on the head", 1, en=("Open the Quran before you, then hold it on your head and call on Allah by "
           "the Prophet and each of the Imams, as in Mafatih al-Jinan."), num="15", days=QADR, tag="Tonight is a Night of Qadr",
           when="Qadr night", doLabel="Mark as done"),
        it("q_jawshan", "Dua Jawshan al-Kabir", 1, en="A thousand names and attributes of Allah, in a hundred sections. Recite it in the night.",
           num="16", days=QADR, tag="Tonight is a Night of Qadr", when="Qadr night", doLabel="Mark as recited"),
        it("q_ziyarat", "Ziyarat of Imam Husayn", 1, en="Recommended on every Night of Qadr. Recite it from wherever you are.",
           num="17", days=QADR, tag="Tonight is a Night of Qadr", when="Qadr night", doLabel="Mark as recited"),
        it("q_23", "Night of the 23rd: extra acts", 1, en=("Surahs al-Ankabut, al-Rum and al-Dukhan, Surah al-Qadr 1,000 times if "
           "you can, and Dua al-Faraj for the Imam of our time again and again."), num="18", days=[22],
           tag="The 23rd night, the most likely Night of Qadr", when="23rd night", doLabel="Mark as done"),
    ],
    "marks": {10: "Passing of Lady Khadija", 15: "Birth of Imam Hasan", 19: "Night of Qadr on its eve; Imam Ali struck",
              21: "Night of Qadr on its eve; martyrdom of Imam Ali", 23: "Night of Qadr on its eve"},
    "w6": [
        ("What", "What is Ramadan?", ["Ramadan is the ninth month of the Islamic lunar calendar. Fasting it is one of the "
          "pillars of practice, the Quran was revealed in it, and it holds Laylat al-Qadr, a night better than a thousand "
          "months. The Prophet called it the month in which we are the guests of Allah."]),
        ("Why", "Why do we fast?", ["The Quran gives the reason: fasting is prescribed so that you may become mindful of Allah "
          "(2:183). It trains the self, wipes away sins and teaches us the hunger of the poor. Imam al-Baqir called it the "
          "spring of the Quran."]),
        ("When", "When is it?", ["Ramadan 1448 is expected to begin around 8 February 2027 by the Umm al-Qura calendar, with "
          "Eid al-Fitr around 9 March. The fast runs each day from true dawn to maghrib. Moon sighting can move these dates "
          "by a day or two, so follow your marja and community."]),
        ("Where", "Where does it apply?", ["Everywhere you are resident. A traveller who goes beyond the set distance does not "
          "fast and makes the day up later, under the rules of their marja. The nights are lived in homes and mosques, with "
          "many joining the Qadr night programmes together."]),
        ("Who", "Who must fast?", ["Every adult, sane Muslim who is not ill, travelling, menstruating or in postnatal bleeding. "
          "Those whose health would be harmed, and in some cases pregnant or nursing mothers, are excused and make up or pay "
          "fidya, as their marja rules."]),
        ("How", "How do I observe it?", ["Make the intention, eat suhoor, avoid what breaks the fast until maghrib, pray on "
          "time, read Quran, recite the daily duas and give generously. Pay zakat al-fitra before the Eid prayer."]),
    ],
    "sayings": [
        ("The month of Allah has come to you with blessing, mercy and forgiveness. In it you are invited as the guests of Allah: "
         "your breaths are glorification, your sleep is worship, your deeds are accepted and your prayers answered.",
         "The Prophet Muhammad", "Sermon welcoming Ramadan, al-islam.org"),
        ("Whoever gives a fasting believer something to break the fast with in this month receives the reward of freeing a "
         "slave and forgiveness of past sins, even if all he can give is half a date or a sip of water.",
         "The Prophet Muhammad", "Sermon welcoming Ramadan"),
        ("Asked what the best deed in this month is, the Prophet answered: keeping away from what Allah has forbidden.",
         "Imam Ali ibn Abi Talib, recounting the sermon", "Uyun Akhbar al-Ridha"),
        ("When you fast, let your hearing, your sight, your tongue and every limb fast too. Do not let the day of your fast be "
         "like a day you do not fast.", "Imam Ja'far al-Sadiq", "al-Kafi"),
        ("Everything has a spring, and the spring of the Quran is the month of Ramadan.", "Imam Muhammad al-Baqir", "al-Kafi"),
        ("On the 23rd night she kept her family awake, feeding them lightly and letting them rest by day, saying that the "
         "truly deprived one is the one deprived of the good of this night.", "Lady Fatima al-Zahra", "Mafatih al-Jinan"),
        ("Dua al-Baha is the supplication Imam al-Baqir recited at sahar in this month.", "Imam Ali al-Ridha", "Mafatih al-Jinan"),
        ("Dua al-Iftitah reached us from the Imam of our time through his deputy Muhammad ibn Uthman, to be recited every night of Ramadan.",
         "Imam al-Mahdi", "Mafatih al-Jinan"),
    ],
    "benefits": [
        ("Forgiveness of sins", "the month is a season of mercy and pardon."),
        ("Mindfulness of Allah", "the stated purpose of the fast in the Quran."),
        ("A night better than a thousand months", "Laylat al-Qadr, when the year's decree is written."),
        ("Duas answered", "the fasting person's prayer at iftar is not turned away."),
        ("The Quran comes alive", "one verse carries the weight of a full reading."),
        ("Mercy for others", "feeding the fasting and zakat al-fitra reach the poor."),
    ],
    "amal": [
        ("Keep the fast with the whole body", "Not only food and drink: guard the eyes, the tongue and the temper."),
        ("Pray on time", "Five prayers at their first time, with the short dua after each one."),
        ("A juz a day", "Finish the Quran in the month, and reflect on a few verses each day."),
        ("Daily duas", "The dua of the day, Dua al-Iftitah at night, and Abu Hamza or al-Baha at sahar."),
        ("Surah al-Qadr", "At suhoor and at iftar, as Mafatih al-Jinan recommends."),
        ("Istighfar and salawat", "Keep the tongue busy with forgiveness and blessings on the Prophet and his family."),
        ("Feed and give", "Open someone's fast, give charity, and pay zakat al-fitra before Eid prayer."),
        ("The Nights of Qadr", "Ghusl, two rak'ahs with 70 istighfar, the Quran on the head, Jawshan al-Kabir and ziyarat."),
    ],
    "days": [
        (1, "1 Ramadan", "The month begins", "Recite the dua on sighting the new moon and set your intention for the month."),
        (10, "10 Ramadan", "Passing of Lady Khadija", "The first believer and the Prophet's wife, who gave her wealth to Islam."),
        (15, "15 Ramadan", "Birth of Imam Hasan", "The Prophet's elder grandson, known for generosity. Many hold iftar gatherings."),
        (19, "19th night", "First Night of Qadr; Imam Ali struck", "Imam Ali was struck at dawn prayer in the mosque of Kufa. Keep the general Qadr acts."),
        (21, "21st night", "Second Night of Qadr; martyrdom of Imam Ali", "The night of mourning for Imam Ali, and a second chance at Laylat al-Qadr."),
        (23, "23rd night", "The most likely Night of Qadr", "Many narrations point here. Add Surahs al-Ankabut, al-Rum and al-Dukhan."),
        (30, "End of the month", "Zakat al-fitra and Eid", "Pay zakat al-fitra before the Eid prayer, and spend the night of Eid in worship."),
    ],
    "faq": [
        ("When does Ramadan 2027 start?",
         "By the Umm al-Qura calendar, 1 Ramadan 1448 falls on about 8 February 2027, with Eid al-Fitr around 9 March. "
         "Most Shia communities confirm the date by moon sighting, so it may be a day later where you live. Set your first "
         "day in the tracker settings and every date moves with it."),
        ("Which nights are Laylat al-Qadr?",
         "The narrations of the Ahl al-Bayt point to the 19th, 21st and 23rd nights, with the 23rd the most likely. Each night "
         "begins at sunset the evening before the day of that number. This tracker adds the special acts on those evenings, "
         "so they appear on days 18, 20 and 22."),
        ("Who does not have to fast?",
         "Fasting is not required of children, travellers beyond the set distance, the sick whose illness fasting would "
         "worsen, women during menstruation or postnatal bleeding, and the very old who cannot manage it. Most make the days "
         "up later or pay fidya. Check the details with your marja's rulings."),
        ("What is zakat al-fitra and when do I pay it?",
         "It is a set amount of staple food, or its value, paid for yourself and everyone you support. It is given on the "
         "night or day of Eid, before the Eid prayer if you pray it, to those in need. Ask your local centre for this year's "
         "amount per person."),
        ("Is my progress saved if I close the page?",
         "Yes. Every tap and tick is saved in your browser at once, so you can close the tab and return on the same device. "
         "Sign in with Google to keep it on your phone and laptop too. Your Ramadan record is separate from your Rajab and "
         "Sha'ban trackers."),
    ],
    "sources": [
        ("Ramadan amaal pack, PDF (duas.org)", DUAS + "pdfs/Ramadhan%20Amaal%20Pack%20-%20www.duas.org.pdf"),
        ("Amaal for Laylat al-Qadr, PDF (duas.org)", DUAS + "pdfs/Amaal%20for%20Laylatul%20Qadr%20-%20duas.org.pdf"),
        ("The 23rd night, Laylat al-Qadr (duas.org)", DUAS + "23Ramadhanaamal.htm"),
        ("The Prophet's sermon welcoming Ramadan and the acts of Laylat al-Qadr (al-islam.org)", "https://al-islam.org/printpdf/book/export/html/16223"),
        ("Month of Ramadan (WikiShia)", "https://en.wikishia.net/view/Month_of_Ramadan"),
    ],
    "steps": [
        ("Set your first day", "Choose the date your community began Ramadan in the settings beside the tracker."),
        ("Tick as you go", "Tick the fast, tap each prayer, and count your istighfar and salawat through the day."),
        ("Watch the Qadr nights", "On the evenings before the 19th, 21st and 23rd, the Qadr acts appear in your list."),
        ("Catch up any time", "Your progress saves on every tap. Open any day from the month view to fill it in."),
    ],
}
PAGES = [SHABAN, RAMADHAN]
SERIES = [("rajab", "Month 7", "Rajab", "Daily dhikr tracker"), ("shaban", "Month 8", "Sha'ban", "The Prophet's month"),
          ("ramadhan", "Month 9", "Ramadan", "The month of fasting")]

# ---------------------------------------------------------------- checks
api = open(os.path.join(ROOT, "functions", "api", "ielts", "[[path]].js"), encoding="utf-8").read()
for P in PAGES:
    m = re.search(P["route"] + r": \[([\d, ]+)\]", api)
    assert m, "MONTH_MAX missing for " + P["route"]
    srv = [int(x) for x in m.group(1).split(",")]
    assert srv == [i["target"] for i in P["items"]], (P["route"], srv)
    for q, a in P["faq"]:
        assert 40 <= words(a) <= 70, (q, words(a))
    assert 40 <= words(P["lede"]) <= 88, (P["slug"], words(P["lede"]))
    assert 70 <= len(P["desc"]) <= 160, (P["slug"], len(P["desc"]))
    assert 30 <= len(P["title"]) <= 60, (P["slug"], len(P["title"]))

# ---------------------------------------------------------------- shell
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


def sec_head(eyebrow, before, accent, after="", sub=""):
    s = (f'<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">{esc(eyebrow)}</span>'
         f'<h2 class="display">{esc(before)} <span class="t6">{esc(accent)}</span>{esc(after)}</h2>')
    if sub:
        s += f'<p class="rj-sub">{sub}</p>'
    return s + "</div>"


def item_card(i, x):
    arabic = "".join(f'<p class="rj-ar" lang="ar" dir="rtl">{esc(a)}</p>' for a in x["ar"])
    tr = f'<p class="rj-tr">{esc(x["tr"])}</p>' if x["tr"] else ""
    if x["target"] > 1:
        how = f'{x["target"]} times a day' + (' <span class="mt-sug">(suggested)</span>' if x.get("suggested") else "")
        ctl = (f'<button type="button" class="rj-minus" aria-label="Take one away from {esc(x["label"])}">&minus;</button>'
               f'<button type="button" class="rj-tap"><span class="rj-ring" style="--p:0"></span><span class="rj-tapin">'
               f'<b class="rj-n">0</b><span class="rj-of">/ {x["target"]}</span><em>Tap +1</em><i class="rj-tick" aria-hidden="true">✓</i></span></button>'
               '<span class="rj-gap" aria-hidden="true"></span>')
    else:
        how = "Once" + (" on Thursdays" if x.get("weekday") == 4 else "")
        ctl = f'<button type="button" class="mt-check" aria-pressed="false"><i aria-hidden="true">✓</i><span>{esc(x.get("doLabel", "Mark as done"))}</span></button>'
    when = f'<span class="mt-when">{esc(x["when"])}</span>' if x.get("when") else ""
    return (f'<article class="rj-item" data-i="{i}" id="mt-{x["id"]}">'
            f'<div class="rj-ihead"><span class="rj-num">{x["num"]}</span><div><h3>{esc(x["label"])}{when}</h3><small>{how}</small></div></div>'
            f'<div class="rj-words">{arabic}{tr}<p class="rj-en">{esc(x["en"])}</p></div>'
            f'<div class="rj-count">{ctl}</div></article>')


def build(P):
    slug, name = P["slug"], P["name"]
    URL = "https://syedcreates.com/" + slug
    OG = f"https://syedcreates.com/img/covers/og/{slug}.jpg"
    TITLE, DESC = P["title"], P["desc"]
    cfg = {"slug": slug, "route": P["route"], "month": P["month"], "monthName": name, "fallbackYear": P["fallbackYear"],
           "fallbackStart": P["fallbackStart"], "marks": {str(k): v for k, v in P["marks"].items()},
           "items": [{k: x[k] for k in ("id", "label", "target", "days", "weekday", "tag", "doLabel") if k in x} for x in P["items"]]}
    graph = [
        person,
        {"@type": "WebPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
         "isPartOf": {"@id": "https://syedcreates.com/#website"}, "inLanguage": "en", "datePublished": DATE, "dateModified": DATE,
         "breadcrumb": {"@id": URL + "#breadcrumb"}, "primaryImageOfPage": {"@type": "ImageObject", "url": OG},
         "about": {"@type": "Thing", "name": f"{name} (Islamic month)"}, "author": {"@id": pid}, "mainEntity": {"@id": URL + "#app"}},
        {"@type": "WebApplication", "@id": URL + "#app", "name": f"{name} daily amaal tracker", "url": URL,
         "applicationCategory": "LifestyleApplication", "operatingSystem": "Any, in a web browser", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "description": DESC, "author": {"@id": pid},
         "featureList": [f"{len(P['items'])} daily and special-night acts with counters and tick boxes", "30 day month view with special days marked",
                         "Progress saved in the browser", "Optional sync across devices with Google sign-in",
                         f"Moon sighting adjustment for the first day of {name}"]},
        {"@type": "HowTo", "@id": URL + "#howto", "name": f"How to observe the daily amaal of {name}",
         "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": d} for i, (t, d) in enumerate(P["amal"])]},
        {"@type": "ItemList", "@id": URL + "#days", "name": f"Special days of {name}", "numberOfItems": len(P["days"]),
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{d[1]}: {d[2]}"} for i, d in enumerate(P["days"])]},
        {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://syedcreates.com/"},
            {"@type": "ListItem", "position": 2, "name": "Shia Islamic laws", "item": "https://syedcreates.com/shia-laws"},
            {"@type": "ListItem", "position": 3, "name": f"{name} amaal guide", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in P["faq"]]},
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
        + f'<meta property="og:description" content="{esc(DESC)}">\n<meta property="og:image" content="{OG}">\n'
        + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
        + f'<meta property="og:image:alt" content="{esc(P["og_alt"])}">\n'
        + '<meta name="twitter:card" content="summary_large_image">\n'
        + f'<meta name="twitter:title" content="{esc(TITLE)}">\n<meta name="twitter:description" content="{esc(DESC)}">\n'
        + f'<meta name="twitter:image" content="{OG}">\n'
        + '<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png?v=7">\n'
        + '<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=7">\n'
        + '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=7">\n<link rel="shortcut icon" href="/favicon.ico?v=7">\n'
        + '<link rel="preload" href="/assets/fonts/web/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
        + '<link rel="preload" href="/assets/fonts/web/plus-jakarta-sans-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>'
        + '<link rel="preload" href="/assets/fonts/web/amiri-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
        + '<link rel="stylesheet" href="/assets/site.css?v=20261216a">\n'
        + f'<link rel="stylesheet" href="/assets/rajab.css?v={V}">\n'
        + f'<link rel="stylesheet" href="/assets/month-tracker.css?v={V}">\n'
        + f'<script type="application/ld+json">{ld}</script>\n</head>\n'
    )
    facts = "".join(f"<div><b>{esc(a)}</b><small>{esc(b)}</small></div>" for a, b in P["facts"])
    hero = f"""<header class="page-hero rj-hero">
  <div class="wrap">
    <div class="crumbs"><a href="/">Home</a> / <a href="/shia-laws">Shia Islamic laws</a> / {esc(name)} amaal guide</div>
    <div class="rj-moonmark" aria-hidden="true">☾</div>
    <div class="rj-kick">{"".join(f"<span>{esc(k)}</span>" for k in P["kick"])}</div>
    <h1 class="display">{esc(P["h1"])}: <span class="tg1">{esc(P["h1b"])}</span></h1>
    <p>{esc(P["lede"])}</p>
    <div class="mt-facts">{facts}</div>
    <p class="rj-by">Written by <a href="/about">Syed Hadi</a> · <time datetime="{DATE}">Published {DATE_H}</time> · Amaal from duas.org and Mafatih al-Jinan</p>
    <div class="rj-cta"><a class="btn btn-primary" href="#rj-panel">Open today's amaal</a><a class="btn rj-ghost" href="#about">The 5W1H of {esc(name)}</a><a class="btn rj-ghost" href="#sayings">Sayings</a></div>
  </div>
</header>
"""
    app = f"""<section class="rj-app-sec" id="rj-app" aria-label="{esc(name)} amaal tracker"><div class="wrap">
  <p class="rj-pre" id="rj-pre" hidden></p>
  <div class="rj-panel" id="rj-panel">
    <div class="rj-top">
      <div class="rj-nav">
        <button type="button" class="rj-arrow" id="rj-prev" aria-label="Previous day">&lsaquo;</button>
        <div class="rj-when"><span class="rj-tag" id="rj-tag">Today</span><b id="rj-day">Day 1 of {esc(name)}</b><small id="rj-date"></small></div>
        <button type="button" class="rj-arrow" id="rj-next" aria-label="Next day">&rsaquo;</button>
      </div>
      <div class="rj-score"><b id="rj-total">0 done</b><span id="rj-pct">0%</span></div>
      <div class="rj-prog" id="rj-prog" role="progressbar" aria-label="This day's progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i id="rj-bar"></i></div>
      <div class="rj-meta"><span class="rj-sync" id="rj-sync" aria-live="polite">Saved on this device</span><button type="button" class="rj-link" id="rj-today" hidden>Back to today</button></div>
    </div>
    <p class="mt-special" id="mt-special" hidden></p>
    <p class="rj-help">Tap a counter once for each recitation, and tick an act when it is done. Everything saves as you go. These are recommended acts{"" if slug == "shaban" else ", apart from the fast and the five prayers"}, so do what you can with a present heart.</p>
    <div class="rj-items">{"".join(item_card(i, x) for i, x in enumerate(P["items"]))}</div>
    <div class="rj-done" id="rj-done" hidden><b>Day complete. May Allah accept it.</b><span>Every act on today's list is done.</span></div>
    <div class="rj-tools">
      <button type="button" class="btn rj-ghost" id="rj-wake" aria-pressed="false">Keep screen on</button>
      <button type="button" class="btn rj-ghost" id="rj-share">Share this guide</button>
      <button type="button" class="btn rj-ghost rj-warn" id="rj-reset">Reset this day</button>
    </div>
  </div>
  <div class="rj-side">
    <div class="rj-card" id="rj-guest">
      <h2 class="rj-h3">Keep it on every device</h2>
      <p>Your progress is already saved in this browser. Sign in with Google to see it on your phone and laptop too.</p>
      <div class="rj-gsi" id="rj-gsi"><span class="rj-muted">Loading sign-in...</span></div>
      <p class="rj-gmsg" id="rj-gmsg" aria-live="polite"></p>
      <small>We keep your name, email, photo and your {esc(name)} progress, nothing else. <a href="/privacy#s-{slug}">Privacy</a></small>
    </div>
    <div class="rj-card" id="rj-acct" hidden>
      <div class="rj-user"><img id="rj-avatar" alt="" width="40" height="40" hidden referrerpolicy="no-referrer"><div><b id="rj-uname"></b><small id="rj-uemail"></small></div></div>
      <p>Your progress syncs to your account after every tap.</p>
      <div class="rj-acts"><button type="button" class="rj-link" id="rj-signout">Sign out</button><button type="button" class="rj-link rj-warn" id="rj-delete">Delete my {esc(name)} data</button></div>
    </div>
    <div class="rj-card">
      <label class="rj-h3" for="rj-moon">When did {esc(name)} begin for you?</label>
      <p>Pick the date of 1 {esc(name)} where you live. Every day on this page follows it.</p>
      <select id="rj-moon"></select>
    </div>
  </div>
</div></section>
"""
    month = ('<section class="bx-sec rj-sec rj-alt" id="month"><div class="wrap">'
             + sec_head("Your month", f"How is my", name, " going?",
                        f'Each square is one day of {esc(name)} and fills as you go. Tap a day to open it. <b id="rj-fulldays">0 days complete</b>.')
             + '<div class="rj-grid" id="rj-grid"></div><p class="mt-legend"><span>Special day or night</span></p></div></section>\n')
    w6 = "".join(f'<article><h3><span>{esc(k)}</span>{esc(t)}</h3>' + "".join(f"<p>{esc(p)}</p>" for p in ps) + "</article>"
                 for k, t, ps in P["w6"])
    about_sec = ('<section class="bx-sec rj-sec" id="about"><div class="wrap">'
                 + sec_head("The 5W1H", f"{name}:", "what, why, when, where, who and how",
                            sub=f"Everything you need to understand the month of {esc(name)} before you begin.")
                 + f'<div class="mt-6">{w6}</div></div></section>\n')
    quotes = "".join(f'<figure><blockquote>{esc(q)}</blockquote><figcaption><b>{esc(w)}</b> · {esc(s)}</figcaption></figure>'
                     for q, w, s in P["sayings"])
    bens = "".join(f"<li><b>{esc(a)}:</b> {esc(b)}</li>" for a, b in P["benefits"])
    say_sec = ('<section class="bx-sec rj-sec rj-alt" id="sayings"><div class="wrap">'
               + sec_head("Benefits and sayings", f"What did the Prophet and the Imams say about", name, "?",
                          sub="Sayings of the Prophet and the Ahl al-Bayt, the Fourteen Infallibles, rendered in plain English. "
                              "The book named under each is where it is recorded.")
               + f'<div class="mt-quotes">{quotes}</div>'
               + f'<h3 class="rj-h3" style="margin-top:34px">The benefits of {esc(name)}</h3><ul class="mt-benefits">{bens}</ul></div></section>\n')
    amal = "".join(f"<li><b>{esc(t)}</b><p>{esc(d)}</p></li>" for t, d in P["amal"])
    amal_sec = ('<section class="bx-sec rj-sec" id="amal"><div class="wrap">'
                + sec_head("Daily amaal", "What should I do every day in", name, "?",
                           sub="The core acts of the month in one list. Every one of them is in the tracker above.")
                + f'<ol class="mt-amal">{amal}</ol></div></section>\n')
    days = "".join(f'<li><span class="mt-d">{esc(d)}</span><b>{esc(t)}</b><p>{esc(p)}</p></li>' for _, d, t, p in P["days"])
    days_sec = ('<section class="bx-sec rj-sec rj-alt" id="days"><div class="wrap">'
                + sec_head("Special days", f"Which days of", name, " are special?",
                           sub="Islamic days begin at sunset, so the night of a date is the evening before it.")
                + f'<ol class="mt-time">{days}</ol></div></section>\n')
    steps = "".join(f"<li><b>{esc(t)}</b><p>{esc(d)}</p></li>" for t, d in P["steps"])
    how_sec = ('<section class="bx-sec rj-sec" id="how"><div class="wrap">'
               + sec_head("How to use it", "How do I use this", "tracker", "?")
               + f'<ol class="rj-steps">{steps}</ol>'
               + '<p class="rj-note">For the rulings behind fasting and prayer, see <a href="/shia-laws">Ayatollah Sistani\'s Islamic Laws, made simple</a>, '
               'and work out your yearly khums with the <a href="/qums">Qums calculator</a>.</p></div></section>\n')
    faq_items = "".join(f'<details class="sp-faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in P["faq"])
    faq_sec = ('<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
               '<div class="sec-head" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
               '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
               f'<div class="sp-faq-list">{faq_items}</div></div></section>\n')
    series = "".join((f'<span aria-current="page"><small>{m}</small><b>{esc(n)}</b><br><small>{esc(d)}</small></span>' if s == slug
                      else f'<a href="/{s}"><small>{m}</small><b>{esc(n)}</b><br><small>{esc(d)}</small></a>') for s, m, n, d in SERIES)
    src_sec = ('<section class="bx-sec rj-sec rj-alt" id="sources"><div class="wrap">'
               + sec_head("Sources", "Where does this", "guidance", " come from?")
               + '<p class="rj-sub">The acts and sayings follow the amaal packs on duas.org, which are drawn from Mafatih al-Jinan by '
               'Shaykh Abbas al-Qummi, with background from WikiShia and al-islam.org. The sayings are summarised in plain English, not '
               'quoted in full; open the sources for the complete texts. For any ruling, follow your own marja and your community\'s moon sighting.</p>'
               + '<ul class="rj-src">' + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in P["sources"]) + "</ul>"
               + f'<h3 class="rj-h3" style="margin-top:30px">The sacred months, one after another</h3><nav class="mt-series" aria-label="Sacred months series">{series}</nav>'
               + '<div class="rj-close"><p class="rj-ar" lang="ar" dir="rtl">اللَّهُمَّ صَلِّ عَلَىٰ مُحَمَّدٍ وَآلِ مُحَمَّدٍ وَعَجِّلْ فَرَجَهُمْ</p>'
               '<p>O Allah, send blessings on Muhammad and the family of Muhammad, and hasten their relief. '
               'May Allah accept our worship and forgive our sins. Please remember us in your prayers.</p></div></div></section>\n')
    cfg_js = "<script>window.MT=" + json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    page = (head + f'<body data-page="{slug}">\n' + nav + hero + '<main id="main">\n'
            + app + month + about_sec + say_sec + amal_sec + days_sec + how_sec + videos_section(slug, name, alt=True) + faq_sec + src_sec + "</main>\n" + foot + "\n"
            + '<script src="/assets/common.js?v=20261103b"></script>\n'
            + '<script src="/assets/search.js?v=20261106b" defer></script>\n'
            + cfg_js + f'<script src="/assets/month-tracker.js?v={V}" defer></script>\n</body>\n</html>\n')
    assert "—" not in page and "–" not in page, "dash found in " + slug
    open(os.path.join(SITE, slug + ".html"), "w", encoding="utf-8").write(page)
    print(f"wrote site/{slug}.html", len(page), "bytes; lede words", words(P["lede"]), "; desc", len(DESC), "; title", len(TITLE))


for P in PAGES:
    build(P)
