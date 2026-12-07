#!/usr/bin/env python3
# Created by: Claude
# Date: 2026-12-02
# Purpose: Sitewide SEO and AEO pass for syedcreates.com, driven by the site's own scorer
#          (netlify/functions/seo-aeo-score.js). Fixes, in order of points at stake:
#            1. Direct answer under the H1: the hero line becomes a 40 to 90 word answer paragraph.
#            2. FAQ sections plus FAQPage schema on hub pages that had no question and answer content.
#            3. Question phrased headings on article and case study pages (ids stay the same).
#            4. Empty alt text written explicitly as alt="" (decorative images next to visible names).
#            5. Meta description and title fixes, including apostrophes that truncate scorer reads.
#            6. Person entity where missing, and OG tags and schema on the noindex utility pages.
#            7. dateModified and sitemap lastmod for every page whose copy changed.
#          The 30 daily posts and the /thirtydays hub get their answer line from build/thirtydays_build.py.
#          Idempotent: safe to run again. Run after the page builders.
# Owner: Syed Hadi
# Usage: python3 build/seo_pass_2026_12_02.py [path/to/site]
import glob
import html as htmllib
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
ROOT = os.path.abspath(ROOT)
SITE = "https://syedcreates.com"
TODAY = "2026-12-02"
OG_IMAGE = f"{SITE}/img/og-card.jpg"

# ---------------------------------------------------------------------------------------------
# 1. Answer paragraph under the H1. Each entry is appended to the existing hero line, which keeps
#    its original wording. Every sentence comes from facts already on the page or in llms.txt.
# ---------------------------------------------------------------------------------------------
LEDE_EXT = {
    "/0-to-10m-10-lessons": "The lessons run from tracking before you create to partners who need named accounts, and each one points to work you can check on this site.",
    "/23-content-types-5-that-sold": "It covers what the 23 types were, what one quarter looked like, and ideas from Lenny Rachitsky, Emily Kramer and Gong that shaped the final five.",
    "/2m-pipeline-100k-budget": "It shows the pipeline math in five lines, how the $100K was spent and three rules for running lean demand when you cannot yet trace every channel to a deal.",
    "/30-day-shadow-ai-discovery-sprint": "The plan runs in six five day blocks: discovery, data flow classification, a risk register, guardrails, team reviews and a living operating model.",
    "/5-years-of-startup-life": "It walks through each leap from testing software to leading product marketing, what each move taught me, and advice for young professionals starting out.",
    "/about": "I work best with security and SaaS teams past the zero to one stage who need a sharp story, a partner motion and an inbound engine, and I completed an MBA at BITS Pilani alongside the day job.",
    "/adventure": "The page counts seven countries visited and 188 still to go, and it collects three videos, the jump, the road trip and the Karbala interview, plus the Medium essays that came out of the trips.",
    "/aeo-seo-case-study": "The results were 27.72% AI visibility, 12K of 42K tracked AI answers and the number one Google answer slot for CNAPP vendors, delivered in three phases by one owner.",
    "/aeo-seo-in-a-box": "Projects come in three sizes, each with a weekly working session and a shared tracker, and the work moves from audit to momentum across 90 days.",
    "/ai-job-search": "Figures on the page are reported by the project author, and your own results depend on your profile and your market.",
    "/ai-search-cnapp-240-percent": "It breaks the work into three phases, audit and baseline, pages built for AI to quote, and measurement that compounds, and it shows where small teams go wrong.",
    "/ai-soc-tool-evaluation-regulated": "It also lists the red flags that reveal demo only AI, what changed in the compliance landscape for regulated teams, and what a strong shortlist looks like before you start.",
    "/ai-spm-7-runtime-security-questions": "The questions cover what is protected at runtime, in line enforcement, agent behavior, self hosted and on prem support, Kubernetes AI workloads, evidence and what happens when the platform fails.",
    "/ai-visibility-checker": "The score estimates how likely ChatGPT, Gemini, Perplexity and AI Overviews are to cite your brand. Full marks on 6 questions and partial marks on 4 earn 16 of 20 points, a score of 80.",
    "/aspm-evaluation-cutting-false-positives": "It also lists the demo questions to ask every vendor and what good looks like in the first 90 days of using the platform.",
    "/best-gtm-consultants-for-security-startups": "Security buyers such as CISOs, platform teams and DevSecOps leads buy differently from other buyers, so the scorecard covers six things to look for, four types of GTM help and the signs that should make you walk away.",
    "/blog": "It is organised into Pipeline Notes, guides and pages, and tools worth bookmarking, so you can find the weekly GTM plays, the buyer guides and the career or travel writing quickly.",
    "/calculator": "Money tools come first, including loan EMI, FIRE, salary growth and mutual fund returns, followed by GTM scorecards for SEO and AEO, AI visibility, partner readiness and go to market health.",
    "/case-studies": "There are six, covering AI search visibility, 240% traffic growth, the 0 to $10M run, a 23 type content matrix, partner programs across regions and a combined GTM and PMM system.",
    "/cert-in-evidence-pipeline-hybrid-cloud": "It covers collecting from control planes first, treating time synchronization as a security control, normalizing everything into one evidence schema, retrieval focused retention and what goes into an export pack.",
    "/cnapp-comparison-checklist-with-scoring": "It explains why evaluations break, how to score proof instead of promises, how to build a weighted model and which questions expose reality, and it ends with a two week proof of value.",
    "/cnapp-cspm-cwpp-explained-for-buyers": "It covers translating the acronyms, when each category is enough, and a checklist to use before signing a contract, with the advice to buy for the gap and not the acronym.",
    "/company-research": "I run account research like this every week for partner mapping and outbound, and we can scope a batch for your ICP on a 30 minute call.",
    "/content-case-study": "The team ran a 23 type content matrix and 12 live moments in one quarter, in three phases with one owner, after content had been ad hoc and sales rarely used it.",
    "/content-in-a-box": "Projects come in three sizes, each with a weekly working session and a shared tracker, and you can start with a free content audit of your website.",
    "/downloads": "The library has four PDFs: the India PMM salary guide 2026, the AI job search setup guide, 30 interview questions with answers and an interview loop and offer playbook.",
    "/events": "The 2026 list has seven events, including KubeCon India, BSides Bangalore, the CNCF day at NetApp, the GrowthX GTM Deep Dive and Marketing After Hours, with photos and notes from each room and what is next on the calendar.",
    "/fire-calculator": "It also shows Lean, Fat and Coast FIRE, and explains the math in plain English, what you pay when you sell and the words you will see.",
    "/fire-math-epf-ppf-nps": "It includes a worked example with illustrative numbers, how the calculator handles each bucket, three common mistakes in Indian FIRE plans and what to do this week.",
    "/fractional-cmo-dubai-saas": "Distributors, VARs and MSSPs drive most enterprise deals in the GCC, so the plan starts with partners, and you can ask for a free GTM audit of your website first.",
    "/fractional-pmm-india": "It covers what a fractional PMM does, when the model works and when it does not, the first 90 days and how it compares with an agency or a full time hire.",
    "/fractional-pmm-vs-agency-vs-full-time-hire": "Share your site and the one thing that is not working, and you get a short Loom walkthrough with the three changes I would make first, with no call needed.",
    "/growth-in-a-box": "Small projects run 30 days, medium projects run 45 days, and longer work is scoped on a call.",
    "/growth-marketing-consultant-dubai": "IST is 90 minutes ahead of Dubai, so working sessions fit the same business day, and you can ask for a free GTM audit of your website before you commit.",
    "/gtm-case-study": "Pipeline had depended on events and outbound, and nobody could trace which channel produced which deal. The work ran in three phases under one owner and grew sessions 240% in 90 days.",
    "/gtm-consultant-bengaluru": "I have worked at a Bengaluru startup since the product was being built, across product, marketing, sales and partners, so the work is hands on with your team.",
    "/gtm-engine": "It covers how the GTM stack grew from five tools to more than thirty, the five buckets of modern GTM, and results such as website sessions up 240% in 90 days.",
    "/gtm-health-check": "It is built for B2B SaaS and security startups. Eight strong answers and two weak ones earn 16 of 20 points, a score of 80, and the two weak answers are where to start.",
    "/gtm-in-a-box": "Every project includes a weekly working session and a shared tracker, and you can start with a free GTM audit of your website.",
    "/gtm-lessons-from-leaders-2026": "Each idea had to come from a piece I could open and read, change a real decision and survive contact with a security startup, and the post ends with what to do this week.",
    "/gtm-plays-behind-0-to-10m": "This first issue of Pipeline Notes is the map. Later issues take one play apart each, with the numbers and a template you can copy.",
    "/gtm-pmm-case-study": "Positioning, demand generation and partnerships had run as separate efforts, each with its own story and numbers, before they were brought together under one owner in three phases.",
    "/gtm-pmm-in-a-box": "Every project includes a weekly working session and a shared tracker, and you can request a free GTM and PMM audit of your website first.",
    "/how-to-build-a-saas-partner-program": "The problem is rarely the partners but the program design, and the guide ends with a 90 day plan to start, drawn from programs built across distributors, MSSPs and resellers.",
    "/insights": "Topics include CNAPP, ASPM, AI-SPM and AI agent security, plus CERT-In evidence pipelines, fractional product marketing and partner program playbooks, written for security and SaaS buyers.",
    "/interview-prep": "The resume and cover letter builder exports to PDF.",
    "/jobs": "Roles are listed from company career pages, and the page also links to an open source AI agent that tailors your CV and cover letter and preps every interview round.",
    "/mcp-ai-agent-threat-model": "It starts by defining what the agent actually is, marks the trust boundaries in the MCP flow and ends with the rule that scale comes after control.",
    "/one-line-positioning-test": "It explains why one line carries so much weight, what positioning actually is and how it differs from a headline, then how I run the test on technical products and what to do this week.",
    "/partner-programs-that-ship-pipeline": "It covers why programs stall, five habits of programs that ship pipeline, what account mapping did for LeanData and why to measure pipeline, not partners.",
    "/partner-readiness-score": "Strong answers on profile and margins but none on deal registration and enablement might score 60, and those two gaps are the usual reason partners sign and never sell.",
    "/partner-revenue-case-study": "Enterprise security deals in India, MENA, Southeast Asia and other regions often run through distributors and resellers, so direct sales alone could not cover those markets.",
    "/partner-revenue-in-a-box": "It can also match your target accounts against partner books to find warm paths into deals, and a free partner revenue audit of your website is on offer.",
    "/playbook": "It lays out the old B2B playbook, six initiatives that drive revenue, how an agent layer runs the revenue workflow, and what a PMM lead's job looks like in 2026.",
    "/pmm-case-study": "It started with a technical CNAPP platform that had no written positioning, no sales enablement and a crowded field of well funded rivals, and it was solved in three phases by one owner.",
    "/pmm-in-a-box": "Projects come in three sizes, each with a weekly working session and a shared tracker, and you can request a free PMM audit of your website.",
    "/pmm-salary-2026": "Pick your level, city, company type and domain to see a low, typical and strong offer band for fixed annual pay, with ranges by title, experience and city and the sources behind the numbers.",
    "/portfolio": "Start with the case studies, the GTM engine, events, AI systems, recognition, the playbook, writing and the about page, since each one links to the numbers behind the story.",
    "/posts": "Topics include non human identity, CERT-In reporting, AgentZ for AI agents, and community events such as the GrowthX GTM Deep Dive and the CNCF day at NetApp Bengaluru.",
    "/privacy": "The calculators run on your device, so the numbers you enter are not sent to any server. Data leaves only when you email yourself a Qums summary or submit a form on the website.",
    "/product-marketing-consultant-india": "Working hours follow IST, workshops run in person in Bengaluru and time is spent with your sales team where they sit.",
    "/qums": "The results show the Qums total payable, and the page explains the sums in English and Urdu, with a sample calculation and the items you do not pay on.",
    "/recognition": "It covers the campaign that painted the town blue, 12 live moments in a single quarter, recognition from Gartner, Frost and Sullivan, KuppingerCole, Omdia and GigaOm, and two years running at BSides Bangalore.",
    "/referral-partners": "You share a name, I run a free call, scope the work and keep you posted on whether it turns into a project, in three steps with no admin.",
    "/runtime-cnapp-vs-agentless-cnapp": "It compares what agentless does well, where it breaks down and what a runtime first CNAPP changes, with a deployment model comparison and the hidden operating cost buyers underestimate.",
    "/salary-in-2046": "It covers what raises in India look like, why switches jump pay, how inflation takes a quiet cut, a worked example with illustrative numbers and what to do this week.",
    "/schedule-meeting": "The call covers your GTM, product marketing, AEO and SEO or content question, and you get a calendar invite and a reminder by email, with times shown in your local timezone.",
    "/seo-aeo-score": "It checks 24 signals and splits them into an SEO score out of 60 and an AEO score out of 40, since search engines and answer engines want overlapping but different things.",
    "/skill-pack": "It works in Claude.ai, the Claude desktop app and Claude Code, and the skills include Prompt Polisher, Humanizer, Company Intel Dossier and SEO Blog Grader.",
    "/software-careers-for-students": "Roles span engineering, data and AI, security, product, design, sales, marketing and operations, and each one lists the skills, a first job title and a 30 day starter project.",
    "/stateful-prompt-firewall": "It covers how multi turn attacks evade per prompt inspection, what red team data shows, how network firewalls solved this with state, and the latency, cost and accuracy trade offs in production.",
    "/systems": "Examples include Mission Control as one hub for GTM tools, quotes that went from days to minutes, plain language requests that return files, and one automated reporting view across channels.",
    "/work": "The areas are product marketing, channel partnerships, GTM strategy, demand and pipeline, community and events, and AI systems for GTM.",
    "/writing": "The articles cover CNAPP, shadow AI, prompt firewalls, AI SOC, CERT-In reporting and non human identity, written through a GTM lens, and the page links to a profile by Humans of Marketing.",
}

# ---------------------------------------------------------------------------------------------
# 2. FAQ sections for hub pages that had no question and answer content. Visible text and the
#    FAQPage JSON-LD are generated from the same data so they always match.
# ---------------------------------------------------------------------------------------------
AUDIT_A = ("Yes. Every service page has a free audit request. I look at your website and positioning and send a short "
           "Loom walkthrough with the three changes I would make first, usually within two working days.")
FAQS = {
    "/": [
        ("Who is Syed Hadi?", "Syed Hadi is a GTM and growth consultant for B2B SaaS and security startups, based in Bengaluru, India. He also leads product marketing and channel partnerships at AccuKnox, a Zero Trust CNAPP and AI security company."),
        ("What services does Syed offer?", "Six fixed scope engagements built on a 90 day roadmap: GTM and PMM together, GTM, PMM, AEO and SEO ranking, content, and partner revenue. Each has a clear deliverable and a price you know before the work starts."),
        ("How long do projects take and what do they cost?", "Small projects run 30 days, medium projects run 45 days and long term work is scoped on a call. Pricing is shared by email on request, and every call ends with a draft 90 day plan."),
        ("Is there a free audit?", AUDIT_A),
    ],
    "/about": [
        ("Who is Syed Hadi?", "Syed Hadi is a GTM and growth consultant for B2B SaaS and security startups, based in Bengaluru, India. He also leads product marketing and channel partnerships at AccuKnox, a Zero Trust CNAPP and AI security company."),
        ("What does Syed help companies with?", "He runs fixed scope engagements for go to market, product marketing, AEO and SEO, content and partner revenue, each built on a 90 day roadmap. Small projects run 30 days, medium projects 45 days, and longer work is scoped on a call."),
        ("Which teams does Syed work best with?", "Security and SaaS teams past the zero to one stage that need a sharp story, a partner motion and an inbound engine that compounds into ARR."),
        ("How do I start working with Syed?", "Book a free 30 minute call on the schedule meeting page. Bring the problem and leave with a draft 90 day plan, whether or not you decide to work together."),
    ],
    "/adventure": [
        ("What is on the Adventure page?", "It collects the parts of Syed's life that do not fit on a LinkedIn profile: a tandem skydive over the Palm in Dubai in 2024, a road trip from Bengaluru to Ooty, a walk from Najaf to Karbala, and the travel essays he wrote afterwards."),
        ("How many countries has Syed visited?", "The page counts seven countries visited so far and 188 still to go, with India as home."),
        ("Where can I read the travel essays?", "They are published on Medium, including My 100 km Walk: Najaf to Karbala and My Journey to Heaven on Earth: Najaf and Karbala. The Adventure page links to each essay."),
    ],
    "/blog": [
        ("What is on the blog?", "Every Medium post in one place: buyer guides on CNAPP, ASPM and AI security, GTM lessons, career notes and travel writing."),
        ("What is Pipeline Notes?", "Pipeline Notes is the weekly series of GTM plays with the numbers behind them. Each issue takes one play apart with a template you can copy, and it is also on Substack."),
        ("How often does the blog update?", "New posts show up on the page as soon as they go live on Medium."),
    ],
    "/brand": [
        ("What is in the brand kit?", "Official logo files in SVG and PNG, the fonts and colour palette, an approved headshot, short and medium bios, and a PDF brand kit."),
        ("Which fonts does the site use?", "Plus Jakarta Sans, Instrument Serif, Inter and JetBrains Mono."),
        ("Who is the brand kit for?", "Event organisers and press who need an accurate bio, headshot and logo for Syed Hadi."),
    ],
    "/case-studies": [
        ("Which case studies are there?", "Six: GTM, PMM, AEO and SEO, content, partner revenue, and a combined GTM and PMM case study. Each covers the problem, what shipped and what changed."),
        ("What results do the case studies show?", "Examples include sessions up 240% in 90 days, 27.72% AI visibility for a CNAPP vendor, $2M of influenced pipeline a year and a 0 to $10M hypergrowth journey."),
        ("Where was the work done?", "At AccuKnox, a cloud and AI security startup, where Syed leads product marketing and channel partnerships."),
    ],
    "/events": [
        ("Which events are on the page?", "The LinkedIn Sales Navigator workshop, Black Hat India, KubeCon India, BSides Bangalore, the CNCF day at NetApp, the GrowthX GTM Deep Dive and Marketing After Hours, with photos and notes from each."),
        ("What happened at Black Hat India?", "Black Hat landed in India for the first time. Team AccuKnox was there, with a keynote by Nathan Hamiel, Frost and Sullivan analysts Heena Juneja and Pranav on stage, and the Semperis India screening of Midnight in the War Room."),
        ("Where can I see what is coming next?", "The Next on the calendar section lists the upcoming rooms and meetups."),
    ],
    "/gtm-engine": [
        ("What is the GTM engine?", "It is how marketing changed, the stack mapped to keep pace, and the AI search work that turned visibility into pipeline at AccuKnox."),
        ("How big has the GTM stack grown?", "Ten years ago five tools were enough. Today a GTM strategist runs more than thirty, and the stack has grown six times in a decade."),
        ("What results did the engine deliver?", "Website sessions grew 240% in 90 days, and AccuKnox moved ahead of Sysdig in AI visibility and ranked for CNAPP vendors."),
    ],
    "/insights": [
        ("What do the insights cover?", "Buyer guides on CNAPP, ASPM, AI-SPM and AI agent security, plus playbooks on product marketing, GTM and partner programs."),
        ("Which guides help evaluate cloud and AI security tools?", "Runtime CNAPP vs agentless CNAPP, how to evaluate an ASPM platform, how to evaluate an AI SOC tool in a regulated environment, a CNAPP comparison checklist with scoring and seven runtime questions for AI-SPM."),
        ("Which guides cover go to market and partners?", "Fractional PMM in India, how to build a SaaS partner program, the best GTM consultants for security startups and the referral partner program."),
    ],
    "/jobs": [
        ("Where do the roles come from?", "Live product marketing, growth and product manager roles listed from company career pages."),
        ("Can I filter the roles?", "Yes, by role, location, seniority and salary."),
        ("How do I apply?", "Apply straight on the employer's site. Each listing links out to the original posting."),
        ("Is there help with applications?", "Yes. The page links to a free open source AI agent on Claude Code that finds roles, tailors your CV and cover letter and preps every interview round."),
    ],
    "/playbook": [
        ("What is the 2026 PMM playbook?", "It explains why the old B2B playbook is dead, six initiatives that drive revenue, and the AI tool stack and agent architecture a PMM lead runs in 2026."),
        ("What does the agent layer do?", "Capture, act, record, surface. The agent layer does the busywork between those steps."),
        ("Why do systems matter?", "Broken systems leak and good systems compound, so the page shows how to build systems that stop the leaks."),
    ],
    "/portfolio": [
        ("What is in the portfolio?", "Case studies with numbers, the GTM engine behind them, events, AI systems, recognition, the playbook, writing and the about page, all on one scroll."),
        ("Where should I start?", "Start anywhere. The case studies show the numbers, the GTM engine explains how the work runs, and the events and recognition pages show the rooms and the awards."),
        ("What are the headline results?", "Sessions up 240% in 90 days, 27.72% AI visibility, $2M of influenced pipeline a year and a 0 to $10M hypergrowth journey at a cloud security startup."),
    ],
    "/posts": [
        ("What are these posts?", "Posts, articles, events and videos from Syed's LinkedIn feed, newest first, collected in one searchable grid."),
        ("What topics do they cover?", "AI security, CNAPP, GTM and community, including non human identity, CERT-In reporting, AgentZ and events such as the GrowthX GTM Deep Dive."),
        ("Can I read a post without leaving the page?", "Yes. Open any card to read the full post in place."),
    ],
    "/privacy": [
        ("Does the site send my calculator inputs to a server?", "No. The calculators run on your device and the numbers you enter are not sent to any server. Data leaves your device only when you choose to email yourself a Qums summary or submit a form on the website."),
        ("Does the app use accounts, ads or tracking?", "No. There is no account, no sign in, no ads and no third party tracking inside the app."),
        ("How do I delete my data?", "Use the Clear all button or delete the app to remove saved inputs. To delete emailed data, write to ssyedhadi14@gmail.com and expect a reply within 30 days."),
    ],
    "/recognition": [
        ("Which analysts have recognised AccuKnox?", "Gartner, Frost and Sullivan, KuppingerCole, Omdia and GigaOm."),
        ("What were the 12 live moments?", "Webinars, offline events and an analyst session in a single quarter, supported end to end by the marketing team, with paid social and email running as one program around them."),
        ("Which events does the page cover?", "Rooms and stages across 2026, including two years running at BSides Bangalore."),
    ],
    "/systems": [
        ("What systems has the marketing team built?", "Five apps that sales, finance and engineering now run on every week, including vibe coded apps, Slack agents and self driving dashboards."),
        ("What is Mission Control?", "Mission Control is the one hub that brings every GTM tool together in one place."),
        ("How much time do the systems save?", "Quotes that took days now take minutes."),
    ],
    "/tools": [
        ("How many tools does the page cover?", "Thirty tools behind a B2B security startup's GTM."),
        ("Which tools are included?", "Claude, Apollo, Factors.ai, Sales Navigator, Lovable, Brevo, LLMLabs, Figma and more."),
        ("Does it explain how each tool is used?", "Yes. Each entry says how the tool is used in the GTM stack."),
    ],
    "/work": [
        ("What areas of work are covered?", "Product marketing, channel partnerships, GTM strategy, demand and pipeline, community and events, and AI systems for GTM."),
        ("Where do the partner programs run?", "India, MENA, APAC, Japan, Europe, Africa and the US."),
        ("How is the work measured?", "Pipeline is the only scoreboard, and every area links to the proof: case studies, playbooks and the rooms filled."),
    ],
    "/writing": [
        ("What has Syed written?", "Ten long form articles in under a hundred days, published on LinkedIn, on CNAPP, shadow AI, prompt firewalls, AI SOC, CERT-In reporting and non human identity."),
        ("Has Syed been featured elsewhere?", "Yes. The page includes a profile by Humans of Marketing."),
        ("Where can I read more?", "The blog collects every Medium post, and the insights page collects the buyer guides and playbooks."),
    ],
}

# ---------------------------------------------------------------------------------------------
# 3. Question phrased headings. Matched on plain heading text. Ids are not touched, so anchors hold.
# ---------------------------------------------------------------------------------------------
CASE_RENAMES = [
    ("Where It Started", 'Where did it <span class="t2">start?</span>'),
    ("The Results", 'What were the <span class="t4">results?</span>'),
]
HEADING_RENAMES = {
    "/aeo-seo-case-study": CASE_RENAMES,
    "/content-case-study": CASE_RENAMES,
    "/gtm-case-study": CASE_RENAMES,
    "/gtm-pmm-case-study": CASE_RENAMES,
    "/partner-revenue-case-study": CASE_RENAMES,
    "/pmm-case-study": CASE_RENAMES,
    "/0-to-10m-10-lessons": [("The scoreboard behind the lessons", "What is the scoreboard behind the lessons?")],
    "/30-day-shadow-ai-discovery-sprint": [("First, I’d define Shadow AI the way the business actually experiences it", "How would I define Shadow AI the way the business actually experiences it?")],
    "/5-years-of-startup-life": [("Lessons from every leap", "What did I learn from every leap?")],
    "/cert-in-evidence-pipeline-hybrid-cloud": [("First, I’d define the problem correctly", "What problem would I define first?")],
    "/cnapp-comparison-checklist-with-scoring": [("Why evaluations break", "Why do evaluations break?")],
    "/fractional-pmm-india": [("When the model works", "When does the fractional model work?")],
    "/gtm-lessons-from-leaders-2026": [("How I picked these", "How did I pick these five ideas?")],
    "/gtm-plays-behind-0-to-10m": [("Why plays beat hacks", "Why do plays beat hacks?")],
    "/how-to-build-a-saas-partner-program": [("Measure what matters", "What should you measure?")],
    "/mcp-ai-agent-threat-model": [("First, I’d define what “the agent” actually is", "What does “the agent” actually mean here?")],
    "/salary-in-2046": [("What the calculator does", "What does the calculator do?")],
    "/software-careers-for-students": [("Before you pick", "What should you know before you pick a role?")],
}

# ---------------------------------------------------------------------------------------------
# 5. Descriptions and titles. Straight apostrophes inside a meta description cut the scorer's read
#    short, so those are rewritten without them. key: path, value: (old text, new text).
# ---------------------------------------------------------------------------------------------
DESC_FIXES = {
    "/posts": "Posts, articles, events and videos from Syed Hadi on LinkedIn about AI security, CNAPP, GTM and community, collected in one searchable grid.",
    "/tools": "30 tools behind the GTM of a B2B security startup: Claude, Apollo, Factors.ai, Sales Navigator, Lovable, Brevo, LLMLabs, Figma and more, with how each is used.",
    "/downloads": "Free PDFs from Syed Hadi: 30 interview questions with answers, the interview and offer playbook, the India PMM salary guide and the AI job search setup guide.",
    "/gtm-pmm-case-study": "How positioning, inbound GTM and partner programs worked together: revenue went 0 to $10M, sessions grew 240% and AI visibility hit 27.72%.",
    "/audit-requested": "Your free website audit request is in. Syed Hadi will review your site and send a short Loom walkthrough with three changes, usually within two working days.",
    "/one-pager-sent": "Your pricing one pager is on its way to your inbox. Every engagement starts with a 30 minute call and ends with a draft 90 day plan.",
    "/skill-pack-thanks": "Your Claude skill pack order is confirmed. Polar has emailed your download link and receipt, and the setup guide inside covers Claude Code too.",
}
TITLE_FIXES = {
    "/interview-prep": "Interview Prep: PMM, Partnerships and Sales Jobs, Bengaluru",
    "/404": "Page Not Found: This Page Moved On | Syed Hadi",
}

NOINDEX_UTILITY = {"/audit-requested", "/one-pager-sent", "/skill-pack-thanks"}
NOINDEX_ALL = NOINDEX_UTILITY | {"/404"}

# ---------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------
changed = {}      # path -> set of change labels
copy_changed = set()  # paths whose visible copy changed (get dateModified and lastmod bumps)


def esc(s):
    return htmllib.escape(s, quote=False)


def plain(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def words(inner):
    t = re.sub(r"<[^>]+>", " ", inner).replace("&nbsp;", " ").replace("&amp;", "&")
    return len(t.split())


def note(path, label, copy=True):
    changed.setdefault(path, set()).add(label)
    if copy:
        copy_changed.add(path)


def url_path(f):
    r = os.path.relpath(f, ROOT)
    return "/" if r == "index.html" else "/" + r[:-5]


LEDE_RE = re.compile(r"(<h1\b[^>]*>[\s\S]*?</h1>)([\s\S]*?)(<p\b)([^>]*>)([\s\S]*?)(</p>)")


def apply_lede(path, h):
    ext = LEDE_EXT.get(path)
    if not ext:
        return h
    m = LEDE_RE.search(h)
    if not m:
        raise SystemExit(f"no lede paragraph found on {path}")
    inner = m.group(5)
    if 40 <= words(inner) <= 90:
        return h  # already an answer paragraph
    base = inner.rstrip()
    if not base.endswith((".", "?", "!")):
        base += "."
    new_inner = base + " " + esc(ext)
    n = words(new_inner)
    if not 40 <= n <= 88:
        raise SystemExit(f"lede on {path} is {n} words, expected 40 to 88")
    note(path, "answer paragraph")
    return h[:m.start(5)] + new_inner + h[m.end(5):]


def rename_headings(path, h):
    pairs = HEADING_RENAMES.get(path)
    if not pairs:
        return h
    for old, new in pairs:
        pat = re.compile(r"(<h2\b[^>]*>)([\s\S]*?)(</h2>)")
        done = False

        def sub(m):
            nonlocal done
            if not done and plain(m.group(2)) == old:
                done = True
                return m.group(1) + new + m.group(3)
            return m.group(0)
        h2 = pat.sub(sub, h)
        if done:
            h = h2
            note(path, "question heading")
    return h


def faq_blocks(path, items):
    url = SITE + (path if path != "/" else "/")
    lis = "".join(f"<details class=\"sp-faq-item\"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in items)
    section = (
        '<section class="bx-sec" data-seo="faq"><div class="wrap bx-faqwrap">'
        '<div class="sec-head reveal" style="text-align:left;margin-left:0"><span class="eyebrow">FAQ</span>'
        '<h2 class="display" id="faq-seo">Frequently asked <span class="t6">questions</span></h2></div>'
        f'<div class="sp-faq-list reveal">{lis}</div></div></section>\n'
    )
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    script = '<script type="application/ld+json" data-k="faq-seo">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    return script + section


def add_faq(path, h):
    items = FAQS.get(path)
    if not items or 'data-seo="faq"' in h or '"FAQPage"' in h:
        return h
    main_end = h.find("</main>")
    if main_end < 0:
        raise SystemExit(f"no </main> on {path}")
    cta = h.find('<section class="bx-sec svc-cta-sec"')
    at = cta if 0 <= cta < main_end else main_end
    note(path, "faq section")
    return h[:at] + faq_blocks(path, items) + h[at:]


IMG_RE = re.compile(r"<img\b[^>]*>")


def fix_alt(path, h):
    """Write explicit alt="" on images that carry a bare alt or none (decorative images beside visible names)."""
    count = 0

    def sub(m):
        nonlocal count
        tag = m.group(0)
        if re.search(r"\salt=", tag):
            return tag
        count += 1
        if re.search(r"\salt(?=[\s/>])", tag):
            return re.sub(r"\salt(?=[\s/>])", ' alt=""', tag, count=1)
        return re.sub(r"\s*/?>$", ' alt="">', tag)
    # leave script bodies alone so JS templates are untouched
    parts = re.split(r"(<script\b[\s\S]*?</script>)", h)
    out = [p if p.startswith("<script") else IMG_RE.sub(sub, p) for p in parts]
    if count:
        note(path, "alt text", copy=False)
    return "".join(out)


def replace_everywhere(h, old, new):
    """Replace a text in its raw, HTML-escaped and JSON-escaped forms (meta tags, OG tags, JSON-LD)."""
    def js(x):
        return json.dumps(x, ensure_ascii=False)[1:-1]
    for o, n in ((old, new), (htmllib.escape(old, quote=True), htmllib.escape(new, quote=True)), (js(old), js(new))):
        if o and o in h:
            h = h.replace(o, n)
    return h


def fix_desc(path, h):
    new = DESC_FIXES.get(path)
    if not new:
        return h
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    if not m:
        return h
    old = htmllib.unescape(m.group(1))
    if old == new:
        return h
    h = replace_everywhere(h, old, new)
    note(path, "description")
    return h


def fix_title(path, h):
    new = TITLE_FIXES.get(path)
    if not new:
        return h
    m = re.search(r"<title>([^<]*)</title>", h)
    if not m:
        return h
    old = htmllib.unescape(m.group(1))
    if old == new:
        return h
    h = replace_everywhere(h, old, new)
    note(path, "title")
    return h


def person_node():
    src = open(os.path.join(ROOT, "about.html"), encoding="utf-8").read()
    for blk in re.findall(r'<script type="application/ld\+json"[^>]*>([\s\S]*?)</script>', src):
        j = json.loads(blk)
        for n in j.get("@graph", []):
            if n.get("@type") == "Person":
                return n
    raise SystemExit("Person node not found on about.html")


def add_person(path, h, person):
    """Pages whose JSON-LD never declares a Person or Organization entity get the shared Person node."""
    if path in NOINDEX_ALL:
        return h
    blocks = re.findall(r'<script type="application/ld\+json"[^>]*>([\s\S]*?)</script>', h)
    if any(re.search(r'"@type"\s*:\s*"(Person|Organization|ProfessionalService|LocalBusiness)"', b) for b in blocks):
        return h
    tag = '<script type="application/ld+json" data-k="person-seo">' + json.dumps({"@context": "https://schema.org", "@graph": [person]}, ensure_ascii=False) + "</script>"
    note(path, "person entity", copy=False)
    return h.replace("</head>", tag + "</head>", 1)


def fix_utility_head(path, h, person):
    """Noindex utility pages: add canonical (not for 404), OG and Twitter tags and a small JSON-LD graph."""
    if path not in NOINDEX_ALL or "<!-- utility-head -->" in h:
        return h
    t = re.search(r"<title>([^<]*)</title>", h).group(1)
    d_m = re.search(r'<meta name="description" content="([^"]*)"', h)
    d = d_m.group(1) if d_m else ""
    url = SITE + path
    extra = ['<!-- utility-head -->']
    if 'name="author"' not in h:
        extra.append('<meta name="author" content="Syed Hadi">')
    if path != "/404" and '<link rel="canonical"' not in h:
        extra.append(f'<link rel="canonical" href="{url}">')
    if 'property="og:title"' not in h:
        extra += [
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="Syed Hadi">',
            '<meta property="og:locale" content="en_IN">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:title" content="{t}">',
            f'<meta property="og:description" content="{d}">',
            f'<meta property="og:image" content="{OG_IMAGE}">',
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
            '<meta property="og:image:alt" content="Syed Hadi, Product Marketing and Partnerships Lead at AccuKnox">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:title" content="{t}">',
            f'<meta name="twitter:description" content="{d}">',
            f'<meta name="twitter:image" content="{OG_IMAGE}">',
        ]
    elif 'property="og:image:alt"' not in h:
        extra.append('<meta property="og:image:alt" content="Syed Hadi, Product Marketing and Partnerships Lead at AccuKnox">')
    graph = [person, {"@type": "WebPage", "url": url, "name": htmllib.unescape(t), "description": htmllib.unescape(d),
                      "isPartOf": {"@id": f"{SITE}/#website"}, "author": {"@id": f"{SITE}/#person"}, "inLanguage": "en-IN"}]
    extra.append('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>")
    note(path, "utility head", copy=False)
    return h.replace("</head>", "".join(extra) + "</head>", 1)


def fix_og_alt(path, h):
    """Pages with an og:image but no og:image:alt (for example /brand) get one from the title."""
    if path in NOINDEX_ALL or 'property="og:image"' not in h or 'property="og:image:alt"' in h:
        return h
    t = re.search(r"<title>([^<]*)</title>", h)
    if not t:
        return h
    tag = f'<meta property="og:image:alt" content="{htmllib.escape(htmllib.unescape(t.group(1)), quote=True)}">'
    note(path, "og image alt", copy=False)
    return re.sub(r'(<meta property="og:image"[^>]*>)', lambda m: m.group(1) + tag, h, count=1)


def bump_dates(path, h):
    if path not in copy_changed:
        return h
    new = re.sub(r'("dateModified"\s*:\s*")\d{4}-\d{2}-\d{2}', lambda m: m.group(1) + TODAY, h)
    return new


def process(f, person):
    path = url_path(f)
    h = open(f, encoding="utf-8").read()
    orig = h
    h = fix_title(path, h)
    h = fix_desc(path, h)
    h = apply_lede(path, h)
    h = rename_headings(path, h)
    h = add_faq(path, h)
    h = fix_alt(path, h)
    h = add_person(path, h, person)
    h = fix_og_alt(path, h)
    h = fix_utility_head(path, h, person)
    h = bump_dates(path, h)
    if h != orig:
        open(f, "w", encoding="utf-8").write(h)


def update_sitemap():
    sp = os.path.join(ROOT, "sitemap.xml")
    s = open(sp, encoding="utf-8").read()
    n = 0
    for path in copy_changed:
        loc = SITE + (path if path != "/" else "/")
        pat = re.compile(r"(<loc>" + re.escape(loc) + r"</loc><lastmod>)\d{4}-\d{2}-\d{2}(</lastmod>)")
        s2, k = pat.subn(r"\g<1>" + TODAY + r"\g<2>", s)
        if k:
            s, n = s2, n + 1
    open(sp, "w", encoding="utf-8").write(s)
    return n


def fix_llms_txt():
    p = os.path.join(ROOT, "llms.txt")
    t = open(p, encoding="utf-8").read()
    old = "free PDFs, including the India PMM salary guide 2026, the AI job search setup guide, the Qums one pager and the brand kit"
    new = "four free PDFs: the India PMM salary guide 2026, the AI job search setup guide, 30 interview questions with answers and the interview loop and offer playbook"
    if old in t:
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
        return True
    return False


def main():
    person = person_node()
    files = [f for f in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True))
             if "/brand-assets/" not in f and "/downloads/" not in f]
    for f in files:
        process(f, person)
    n = update_sitemap()
    llms = fix_llms_txt()
    by = {}
    for p, labels in changed.items():
        for l in labels:
            by[l] = by.get(l, 0) + 1
    print(f"pages touched: {len(changed)}  sitemap lastmod bumped: {n}  llms.txt fixed: {llms}")
    for l, c in sorted(by.items(), key=lambda x: -x[1]):
        print(f"  {l}: {c}")
    missing = [p for p in LEDE_EXT if p not in {url_path(f) for f in files}]
    missing += [p for p in FAQS if p not in {url_path(f) for f in files}]
    if missing:
        print("WARNING unknown paths:", missing)


if __name__ == "__main__":
    main()
