"""
Created by: Claude (for Syed Hadi)
Date: 2026-12-08
Purpose: Single source of TEF Canada content (score tables, modules, videos, tips, plans, FAQ) used by
         build/tef_page.py (site/tef.html) and build/tef_cheatsheets.py (the four one page PDFs), so the
         page and the PDFs never disagree.
Owner: Syed Hadi (syedcreates.com)
Sources: IRCC language test equivalency charts (TEF Canada, tests from 11 Dec 2023) and
         Le francais des affaires (CCI Paris Ile-de-France) TEF Canada presentation and sample papers.
"""

# NCLC level -> (low, high) section score, for tests taken from 11 December 2023. Scores run 0 to 699.
# Order of columns: CO (listening), CE (reading), EE (writing), EO (speaking).
NCLC = [
    (10, (546, 699), (546, 699), (558, 699), (556, 699)),
    (9, (503, 545), (503, 545), (512, 557), (518, 555)),
    (8, (462, 502), (462, 502), (472, 511), (494, 517)),
    (7, (434, 461), (434, 461), (428, 471), (456, 493)),
    (6, (393, 433), (393, 433), (379, 427), (422, 455)),
    (5, (352, 392), (352, 392), (330, 378), (387, 421)),
    (4, (306, 351), (306, 351), (268, 329), (328, 386)),
]
TARGET = {"co": 434, "ce": 434, "ee": 428, "eo": 456}  # NCLC 7 minimum per module

FORMAT = [
    ("Compréhension orale (listening)", "40 min", "40 multiple choice questions, each recording played once"),
    ("Compréhension écrite (reading)", "60 min", "40 multiple choice questions, short notices to long articles"),
    ("Expression écrite (writing)", "60 min", "A: continue a news article, 80+ words (25 min). B: argue your view, 200+ words (35 min)"),
    ("Expression orale (speaking)", "15 min", "A: ask questions to get information (5 min). B: convince a friend (10 min)"),
]

V = lambda i, t, c: {"id": i, "t": t, "c": c}

MODULES = [
    {
        "id": "co", "code": "CO", "name": "Compréhension orale", "en": "Listening",
        "meta": "40 min, 40 questions, heard once",
        "target": "434 out of 699",
        "intro": "NCLC 7 needs 434 or more out of 699. The audio plays once and the questions get harder as you go, so the skill is catching the key detail the first time and moving on.",
        "videos": [
            V("-vmzaPVkRDI", "TEF Canada Listening: Compréhension Orale 1 with transcription and answers", "MockNest"),
            V("sMRKa_KGsKo", "TEF Canada Listening Practice Test 3: 40 questions with answers (2026)", "Élite TEF prep"),
            V("yTiIpZ4uA5w", "TEF Canada CO Listening: new test with new questions", "French Prep"),
            V("J9G1pP-obE0", "TEF Canada Listening Practice: announcement questions", "Learn French With Denisha"),
        ],
        "tips": [
            "Read the question and all four options before the audio starts. Decide what you are listening for: a place, a time, a reason or an opinion.",
            "Each recording is played once. If you miss an answer, pick your best guess at once and lock onto the next question.",
            "A wrong answer and a blank both score 0, so answer every question. Never leave a blank.",
            "Expect the answer in other words. The audio says \"il est complet\" and the option says \"il n'y a plus de place\".",
            "In interviews and radio debates, listen for the speaker's opinion and tone, not just the facts.",
            "Train on real French at natural speed every day: RFI, Radio-Canada and France Info, not only slow learner audio.",
        ],
        "hacks": [
            "Negatives are the classic trap: \"ne ... plus\", \"ne ... jamais\", \"ne ... que\" (only) all flip the meaning.",
            "When a speaker corrects themselves (\"mardi, enfin non, jeudi\"), the last version is the answer.",
            "An option that repeats the exact words from the audio is often the distractor. The right one usually paraphrases.",
            "Learn French numbers cold: soixante-dix, quatre-vingts, quatre-vingt-dix, and times like 18 h 30.",
            "Know Canadian and Belgian or Swiss variants too: septante, nonante, \"magasiner\", \"fin de semaine\".",
        ],
        "plan": [
            ("Week 1", "Learn the format with the official sample questions, then do 20 minutes of French news audio a day."),
            ("Week 2", "Short announcements and messages: 15 a day, answer before you check the transcript."),
            ("Week 3", "Interviews and radio debates: note the speaker's view and the reason in one line each."),
            ("Week 4 on", "A full 40 minute mock test every week. Sort each mistake: vocabulary, speed, negation or paraphrase."),
        ],
        "phrases_title": "Words that flip the answer",
        "phrases": ["ne ... plus = no longer", "ne ... que = only", "pourtant, cependant = however", "en revanche = on the other hand", "sauf = except", "dès que = as soon as"],
        "traps": ["Choosing the option that repeats words you heard.", "Missing a negation in a fast sentence.", "Freezing on a missed question and losing the next one.",
                  "Confusing similar numbers: 60, 70, 80 and 90.", "Leaving a question blank instead of guessing."],
        "parts": [("Daily life", "Announcements, phone messages, short dialogues."), ("Services", "Shops, transport, booking, work instructions."),
                  ("Media", "Radio news, adverts, short reports."), ("Opinion", "Interviews and debates. The hardest part.")],
        "stats": [("40 min", "for the module"), ("40", "questions, 4 options"), ("1x", "each recording heard once"), ("434", "of 699 for NCLC 7")],
        "week7": ["Format and sample questions", "Announcements and messages", "Numbers, times, prices", "Interviews: opinion and reason", "Full mock, review every error", "Radio news, 30 minutes", "Second full mock"],
    },
    {
        "id": "ce", "code": "CE", "name": "Compréhension écrite", "en": "Reading",
        "meta": "60 min, 40 questions",
        "target": "434 out of 699",
        "intro": "NCLC 7 needs 434 or more out of 699. You get an hour for 40 questions, from signs and adverts to long opinion pieces, so time control decides your score as much as your French.",
        "videos": [
            V("5-Y6llUX2ns", "TEF Canada Reading Comprehension: Exam 1 mock test", "MockNest"),
            V("DDDt-2PaTo0", "TEF Canada Mock Exam: Reading Comprehension, new format with answers", "Prep Your TEF"),
            V("jC1lsoJtE88", "TEF Compréhension écrite, new format: reading questions 8 to 13", "French Excellence Classes"),
            V("sjRgNyz_2ko", "TEF Canada Compréhension écrite: full exam with correction", "TEF.Channel"),
        ],
        "tips": [
            "Budget about 1 minute a question for the short texts so you bank time for the long articles at the end.",
            "Read the question first, then scan the text for it. You do not need to understand every word to answer.",
            "For gap sentences, check grammar as well as meaning: gender, plural and the verb tense the gap needs.",
            "Watch the logical connectors: \"donc\", \"pourtant\", \"en revanche\" and \"en effet\" tell you what the writer really thinks.",
            "In opinion texts, separate the writer's view from views the writer only reports (\"certains pensent que\").",
            "Answer every question. Wrong and blank both score 0, so a guess can only help.",
        ],
        "hacks": [
            "Read the title, the first line and the last line of a long text first. The main idea is usually there.",
            "Mark any question that takes more than 2 minutes, pick a best guess and come back if time is left.",
            "Options with absolute words like \"toujours\", \"jamais\" or \"tous\" are often wrong.",
            "Build a list of synonyms you meet in mocks: \"gratuit\" = \"sans frais\", \"interdit\" = \"non autorisé\".",
            "Read one French news article a day (Le Monde, Radio-Canada, La Presse) and summarise it in one line.",
        ],
        "plan": [
            ("Week 1", "Official sample questions, then 2 short texts a day with a timer."),
            ("Week 2", "Gap sentences and connectors: 20 a day, note the grammar rule behind each miss."),
            ("Week 3", "Long opinion texts: main idea, writer's view, tone. One a day in under 8 minutes."),
            ("Week 4 on", "A full 60 minute mock each week. Track time per question, not just your score."),
        ],
        "phrases_title": "Connectors to spot",
        "phrases": ["donc, ainsi = so", "pourtant, toutefois = yet, however", "en effet = indeed (gives proof)", "bien que + subjonctif = although",
                    "en revanche = by contrast", "c'est pourquoi = that is why"],
        "traps": ["Spending 5 minutes on one question early on.", "Reading the whole text before reading the question.", "Taking a view the writer only reports as the writer's own.",
                  "Ignoring gender or plural in a gap sentence.", "Leaving blanks at the end when time runs out."],
        "parts": [("Everyday", "Signs, adverts, forms, short messages."), ("Gaps", "Sentences and short texts with a missing word."),
                  ("Fast reading", "Several short texts, find the one that matches."), ("Long texts", "Press and opinion articles. The hardest part.")],
        "stats": [("60 min", "for the module"), ("40", "questions, 4 options"), ("1.5 min", "average per question"), ("434", "of 699 for NCLC 7")],
        "week7": ["Format and sample questions", "Signs, ads and forms", "Gap sentences: grammar", "Connectors and tone", "Full mock, timed", "Long opinion articles", "Second full mock"],
    },
    {
        "id": "ee", "code": "EE", "name": "Expression écrite", "en": "Writing",
        "meta": "60 min, 2 sections",
        "target": "428 out of 699",
        "intro": "NCLC 7 needs 428 or more out of 699. Two examiners mark you on how well you do each task, how clearly you organise it, and the range and accuracy of your French. Clear and correct beats long and risky.",
        "videos": [
            V("qox4RteJ128", "How to Prepare for TEF Canada Writing Test: Section A", "BBarters"),
            V("WuQJulZVMfU", "TEF Expression Écrite Section A: 1 topic and 1 model answer", "TEF training"),
            V("e-zKKUIAwOI", "TEF Canada Expression Écrite Section B (B2/C1)", "TEF training"),
            V("tgXaE2KuTyI", "CLB 7 TEF Canada Expression Écrite Section B: full example", "Funsey French"),
        ],
        "tips": [
            "Section A (25 min, 80+ words): continue the news article in the same journalistic style, third person, past tenses, in several paragraphs.",
            "In section A, move the story on: add what happened next, a reaction or a witness, and an outcome. Do not repeat the start.",
            "Section B (35 min, 200+ words): state your position early and develop at least 3 arguments, each with an example.",
            "Plan for 3 to 5 minutes before you type. A clear plan is the fastest way to a better organisation mark.",
            "Use a range of tenses and structures correctly: passé composé with imparfait, the conditional, and one or two subjunctives.",
            "Keep 3 to 4 minutes at the end of each section to check agreement, accents and verb endings.",
        ],
        "hacks": [
            "Aim for about 100 to 120 words in A and 250 to 300 in B. Under the minimum costs marks; much more adds errors.",
            "Learn 6 connectors that you can use without thinking: d'abord, ensuite, de plus, cependant, par exemple, en conclusion.",
            "Use a simple, safe structure you know is right rather than a long sentence you are unsure of.",
            "Paraphrase the prompt in your first line instead of copying it.",
            "On the computer, learn to type French accents fast before test day. Missing accents count as errors.",
        ],
        "plan": [
            ("Week 1", "Read the official topics. Write one section A a day in 25 minutes, then fix tenses."),
            ("Week 2", "Section B structure: opinion, 3 arguments with examples, conclusion. One a day in 35 minutes."),
            ("Week 3", "Grammar repair: agreements, past tenses, the subjunctive after \"il faut que\" and \"bien que\"."),
            ("Week 4 on", "Both sections back to back in 60 minutes, twice a week. Ask a teacher or tutor to mark one a week."),
        ],
        "phrases_title": "Ready made phrases",
        "phrases": ["Selon les témoins, ... / D'après la police, ...", "Quelques heures plus tard, ...", "À mon avis, ... / Je suis convaincu(e) que ...",
                    "Tout d'abord ... De plus ... Enfin ...", "Certes ..., mais ...", "Pour conclure, ..."],
        "traps": ["Writing section A as a personal letter instead of a news article.", "Going under 80 words in A or 200 in B.", "No clear opinion in section B.",
                  "Missing accents and agreement errors from rushing.", "Memorised paragraphs that do not fit the topic."],
        "parts": [("Task", "Did you do exactly what was asked, with enough detail?"), ("Organisation", "Paragraphs, logical order, connectors."),
                  ("Vocabulary", "Range and precision for the topic."), ("Grammar", "Range of structures, accuracy, spelling and accents.")],
        "stats": [("60 min", "two sections"), ("80+", "words in A (25 min)"), ("200+", "words in B (35 min)"), ("428", "of 699 for NCLC 7")],
        "week7": ["Section A structure", "Section A: news style, past tenses", "Section B plan: 3 arguments", "Connectors and paraphrase", "Both sections, 60 min", "Fix 3 grammar points", "Second full timed attempt"],
    },
    {
        "id": "eo", "code": "EO", "name": "Expression orale", "en": "Speaking",
        "meta": "15 min, 2 sections",
        "target": "456 out of 699",
        "intro": "NCLC 7 needs 456 or more out of 699, the highest bar of the four. It is a live conversation with an examiner: in A you ask questions, in B you persuade. Keep talking, react and stay polite.",
        "videos": [
            V("uw8WNmcSpeE", "TEF Canada Speaking Test: Mastering Sections A and B, tips and sample responses", "French tweets"),
            V("cN-mgZqPNCc", "TEF Expression Orale Section A: ask the right questions and score better", "Stalin Grewal"),
            V("0ONIiCBPank", "TEF Canada: tips for the oral test, section B", "French Action"),
            V("ZyTP0wTaQjQ", "TEF Canada Speaking: Expression Orale sections A and B simulation", "Francophone Elite"),
        ],
        "tips": [
            "Section A (5 min): you call about an advert. Greet, say why you are calling, then ask about 10 clear questions covering every part of the ad.",
            "In section A, react to each answer and ask a follow up (\"Et si ...?\", \"Est-ce que c'est compris dans le prix ?\"). Listening well is marked too.",
            "Use the polite \"vous\" form and a mix of question types: est-ce que, inversion and question words.",
            "Section B (10 min): convince a friend to try what the ad offers. Give several arguments with personal examples.",
            "When the examiner objects, do not give in. Acknowledge (\"Je comprends, mais ...\") and answer with a new argument.",
            "Speak at a steady pace. Clear, correct sentences score better than fast, broken ones.",
        ],
        "hacks": [
            "Prepare a mental checklist for section A: price, dates, place, conditions, what is included, how to book.",
            "Buy thinking time naturally: \"C'est une bonne question\", \"Laisse-moi réfléchir\".",
            "In B, use \"tu\" with your friend and keep it warm and natural. In A, keep \"vous\".",
            "Record yourself on a phone, then list your 3 most frequent mistakes and fix one each day.",
            "End both sections properly: thank the person in A, and sum up your best argument in B.",
        ],
        "plan": [
            ("Week 1", "Study the official sample topics. Write 10 questions for any advert in 3 minutes, then ask them aloud."),
            ("Week 2", "Section B: 5 arguments for any offer, plus a reply to the 3 most likely objections."),
            ("Week 3", "Speak with a tutor or partner 3 times a week in full timed simulations of A and B."),
            ("Week 4 on", "One recorded simulation every other day. Fix the top 3 errors from each recording."),
        ],
        "phrases_title": "Phrases that score",
        "phrases": ["Bonjour, je vous appelle au sujet de votre annonce ...", "Pourriez-vous me dire si ... ?", "Est-ce que c'est compris dans le prix ?",
                    "Imagine un peu : ...", "Je comprends ton point de vue, mais ...", "Franchement, tu ne le regretteras pas !"],
        "traps": ["Asking only 3 or 4 questions in section A.", "Ignoring the examiner's answers and reading a list.", "Agreeing with the examiner too soon in section B.",
                  "Switching between tu and vous in the same section.", "Long silences: say something while you think."],
        "parts": [("Section A", "Get information: about 10 questions on an advert, by phone."), ("Section B", "Persuade a friend to take up an offer, answer objections."),
                  ("Interaction", "React to answers, follow up, stay polite."), ("Language", "Range, accuracy, pronunciation and fluency.")],
        "stats": [("15 min", "with an examiner"), ("5 min", "section A, ask"), ("10 min", "section B, persuade"), ("456", "of 699 for NCLC 7")],
        "week7": ["Section A: 10 questions", "Question forms and vous", "Section B: 5 arguments", "Answering objections", "Full A and B, recorded", "Fix 3 errors", "Second full simulation"],
    },
]

STUDY_PLAN = [
    ("Weeks 1 to 2", "Baseline and format", "Take one full timed mock of all four modules to find your weakest module. Read the official TEF Canada sample papers so nothing on test day is a surprise."),
    ("Weeks 3 to 4", "Comprehension first", "Daily: 30 minutes of French audio (news or podcasts) and one article. Three timed sets of CO and CE questions a week."),
    ("Weeks 5 to 6", "Writing and speaking", "Write section A and B on alternate days and get feedback. Three speaking simulations a week with a tutor or partner."),
    ("Week 7", "Full mocks", "Two full timed mocks of all four modules on a computer, back to back, about 3 hours each. Stamina matters."),
    ("Week 8", "Fix and book", "Work only on the weakest module and your top 3 error types. Book the test and plan the day."),
]

OFFICIAL = [
    ("https://lefrancaisdesaffaires.fr/en/tests-diplomas/prepare-for-the-tef", "Le français des affaires: prepare for the TEF", "The test maker's own preparation page, sample tests and workshops."),
    ("https://www.lefrancaisdesaffaires.fr/wp-content/uploads/2024/10/tef-exemples-epreuves-ce.pdf", "Official sample questions: reading (PDF)", "Example questions for compréhension écrite in the current format."),
    ("https://www.lefrancaisdesaffaires.fr/wp-content/uploads/2024/10/tef-exemples-epreuve-ee.pdf", "Official sample topics: writing (PDF)", "Example section A and B topics for expression écrite."),
    ("https://www.lefrancaisdesaffaires.fr/wp-content/uploads/2024/10/tef-exemples-epreuve-eo.pdf", "Official sample topics: speaking (PDF)", "Example adverts and topics for expression orale sections A and B."),
    ("https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/documents/language-requirements/language-testing.html", "IRCC: language test results for Express Entry", "Which tests IRCC accepts and how NCLC levels are used."),
]

FAQ = [
    ("What TEF Canada score do I need for NCLC 7?", "For tests taken from 11 December 2023, NCLC 7 needs at least 434 out of 699 in listening (compréhension orale), 434 in reading (compréhension écrite), 428 in writing (expression écrite) and 456 in speaking (expression orale). You need NCLC 7 in each module separately; a high score in one does not make up for a low score in another."),
    ("Why is NCLC 7 the minimum target?", "NCLC 7 in all four abilities adds 50 bonus CRS points in Express Entry if your English is CLB 5 or higher (25 points otherwise), makes you eligible for the French-language proficiency category draws, and meets the Federal Skilled Worker minimum when French is your first official language. Below NCLC 7 in any one ability, you lose the bonus."),
    ("How long is the TEF Canada?", "About 2 hours 55 minutes on one day: listening 40 minutes, reading 60 minutes, writing 60 minutes and speaking 15 minutes with an examiner. For immigration you must take all four modules in the same session."),
    ("How is TEF Canada scored?", "Each module is scored from 0 to 699 and converted to an NCLC level from 1 to 12. In listening and reading each correct answer is worth a point and a wrong or blank answer is worth 0, so always answer every question. Writing and speaking are marked by trained examiners."),
    ("Which scores do I enter in my Express Entry profile?", "IRCC tells Express Entry candidates to enter the \"Équivalence ancien score\" (previous score equivalency) shown on the TEF Canada certificate for each ability, whatever date you took the test. Entering the new 0 to 699 scores in the wrong fields is a common mistake that can lead to a refusal."),
    ("How long is a TEF Canada result valid?", "Two years from the test date for Canadian immigration. Your result must still be valid on the day you submit your application."),
    ("Do I need all four modules for citizenship?", "No. For a Canadian citizenship application you only need listening and speaking, at NCLC 4 or higher. For permanent residence through Express Entry you take all four."),
    ("What French level do I need for NCLC 7?", "Most people need a solid B2 in French to reach NCLC 7 in every module. If you are below B1 now, build general French first and leave test practice for the last two to three months."),
    ("How long does it take to prepare for TEF Canada?", "From a good B1 or B2 level, 8 weeks of daily practice with the plan on this page is realistic. From A2, plan for 6 to 12 months of general French first."),
    ("Is TEF Canada or TCF Canada easier?", "Neither is easier overall; they test the same four skills and IRCC accepts both. TEF Canada speaking is a live role play with an examiner, while TCF Canada has three shorter speaking tasks and its writing has three tasks. Pick the one whose format suits you and has dates near you."),
    ("Do I need to sign in? What is stored?", "No sign-in is needed to read the tips, watch the videos, download the cheat sheets or use the score checker. Sign in with Google only if you want to track your progress: we then save your name, email, profile photo link, the TEF scores you choose to save, your plan ticks, the videos you have played, the cheat sheets you have downloaded and your test date. It is the same sign-in as the IELTS page, and you can delete your TEF data from the dashboard at any time."),
    ("Are the videos on this page official?", "No. They are third party YouTube videos picked for clear strategy and full examples. The official sample papers and preparation pages from Le français des affaires are linked in the Resources section. This site is not affiliated with Le français des affaires, the CCI Paris Île-de-France or IRCC."),
]

RELATED = [
    ("/pte-tef-preparation-guide", "Careers, jobs and migration", "PTE, IELTS General and TEF Canada Preparation Guide 2026"),
    ("/ielts", "Careers, jobs and migration", "IELTS General Training Course, Mock Tests and AI Marking"),
    ("/pr-points-calculator", "Careers, jobs and migration", "Australia PR Points and Canada CRS Calculator 2026"),
    ("/canada", "Careers, jobs and migration", "Canada Map for IT Careers: Jobs, Pros and Cons"),
    ("/interview-prep", "Careers, jobs and migration", "Interview Prep: PMM, Partnerships and Sales Jobs, Bengaluru"),
    ("/jobs", "Careers, jobs and migration", "Growth, PMM and Product Manager Jobs"),
]
