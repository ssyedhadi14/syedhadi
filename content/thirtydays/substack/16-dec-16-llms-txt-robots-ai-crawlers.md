Title: Dec 16 | Day 16 of 30: llms.txt, robots.txt and AI Crawlers: Let the Right Bots In
Subtitle: How to manage AI crawlers like GPTBot, OAI-SearchBot, PerplexityBot and ClaudeBot, what llms.txt is, and a sensible default for B2B sites.
Schedule: 2026-12-16 08:00 IST
Web version: https://syedcreates.com/thirtydays/dec-16-llms-txt-robots-ai-crawlers

---

*Day 16 of 30 in 30 Days of Search to Revenue. AEO: get quoted by AI. All 30 days: [syedcreates.com/thirtydays](https://syedcreates.com/thirtydays)*

You cannot be quoted by an engine that cannot read you. Many sites are blocking AI crawlers without realising it, sometimes through a default setting in their CDN or security tool. Today we fix access.

## Know the main crawlers

AI companies use different user agents for different purposes. Common ones include:

- **OpenAI:** `GPTBot` (training), `OAI-SearchBot` (search features), `ChatGPT-User` (fetches pages when a user asks)
- **Anthropic:** `ClaudeBot` and related agents for Claude
- **Perplexity:** `PerplexityBot`, plus user triggered fetches
- **Google:** `Google-Extended` is a control token for whether your content is used to train and ground Gemini models. Regular `Googlebot` still handles Search, including AI Overviews.
- **Apple:** `Applebot-Extended` controls use in Apple's AI training
- **Common Crawl:** `CCBot`, a public dataset many models have used

User agent names and their purposes change, so check each company's official documentation before making decisions.

## Decide your policy

There are two separate questions:

1. **Do you want to appear in AI search and answers?** For most B2B companies selling to other businesses, the answer is yes. Allow search and user triggered agents.
2. **Do you want your content used for model training?** This is a business and values choice. Some companies allow it to increase long term visibility. Others block training while still allowing search.

Make the choice deliberately, write it down, and implement it consistently.

## Check three places

1. **robots.txt:** make sure you are not blocking the agents you want. A rule like `User-agent: * Disallow: /` blocks everyone.
2. **Your CDN or firewall:** many bot protection settings block AI crawlers by default. Check your provider's bot management settings.
3. **Your server logs:** search for the user agents above. If they never appear, or always receive 403 errors, something is blocking them.

## What is llms.txt?

llms.txt is a proposed standard: a plain text Markdown file at `yourdomain.com/llms.txt` that gives language models a curated summary of your site and links to your most important pages. Think of it as a guided tour for machines.

Be honest about its status: it is a community proposal, not an official standard, and AI companies have not all confirmed they use it. It is cheap to create, harmless, and it forces you to articulate what matters on your site, which is valuable on its own.

A simple llms.txt includes:

- Your name and a one paragraph summary (your canonical description from Day 15)
- Sections for products, key guides, pricing, and company information
- One line descriptions next to each link

## Make pages easy to read without JavaScript

Some AI crawlers do not run JavaScript fully. If your content only appears after scripts run, they may see an empty shell. Server render or statically generate important pages, and keep key content in clean HTML.

## Your task for today

1. Read your robots.txt and decide your policy for each agent.
2. Check your CDN or firewall bot settings.
3. Search your logs for AI crawler visits from the past month.
4. Create an llms.txt with your summary and 15 to 30 key links.

Tomorrow: getting cited by the sources AI engines already trust.

## FAQ

**Should I block GPTBot?**

It depends on whether you want your content used for OpenAI model training. Blocking GPTBot does not necessarily stop your pages from appearing in ChatGPT search, which uses separate agents like OAI-SearchBot. Decide on training and search access separately.

**Does llms.txt help with AI search rankings?**

There is no confirmed evidence that llms.txt directly improves rankings or citations, and it is not an official standard. It is low effort and can help some tools understand your site, so many teams add it as a reasonable precaution.

---

**Tomorrow, Dec 17:** Get Cited Where AI Looks: Reviews, Communities, Lists and Expert Mentions

Read this post with its checklist on the web: [syedcreates.com/thirtydays/dec-16-llms-txt-robots-ai-crawlers](https://syedcreates.com/thirtydays/dec-16-llms-txt-robots-ai-crawlers)

If this was useful, forward it to one person on your team. And if you want this built for your company, [book a call](https://syedcreates.com/schedule-meeting).