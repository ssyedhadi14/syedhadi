Title: Dec 4 | Day 4 of 30: The One Afternoon Technical SEO Checklist for Startup Websites
Subtitle: A practical technical SEO checklist: crawling, indexing, sitemaps, canonicals, speed and mobile, in the order that matters.
Schedule: 2026-12-04 08:00 IST
Web version: https://syedcreates.com/thirtydays/dec-04-technical-seo-checklist

---

*Day 4 of 30 in 30 Days of Search to Revenue. SEO: get found. All 30 days: [syedcreates.com/thirtydays](https://syedcreates.com/thirtydays)*

Great content on a broken site does not rank. Technical SEO sounds intimidating, but for most startup websites the essentials fit into one afternoon. Here is the checklist I run first on every site, in order of impact.

## 1. Can Google find and index your pages?

- Open **Google Search Console**. If you do not have it set up, do that first. It is free and it is the source of truth.
- Check the **Pages** report. Look at "Not indexed" reasons. "Crawled, currently not indexed" usually means thin or duplicate content. "Discovered, currently not indexed" often means weak internal links or crawl budget issues.
- Search `site:yourdomain.com` on Google for a rough count. If it is far lower than your real page count, something is blocked.

## 2. Is anything blocking crawlers by accident?

- Open `yourdomain.com/robots.txt`. Make sure it does not contain `Disallow: /` for all agents. This happens more often than you would think after a redesign.
- Check important pages for a `noindex` meta tag. Staging settings sometimes leak into production.
- If you use a JavaScript framework, view the page source (not the inspector). If your main content is not in the raw HTML, search engines may see an empty page. Use server side rendering or static generation for marketing pages.

## 3. Do you have a clean XML sitemap?

- It should list every page you want indexed, and nothing you do not.
- Each URL should return a 200 status, be the canonical version, and not be blocked by robots.txt.
- Include `lastmod` dates that change only when the content really changes.
- Submit it in Search Console.

## 4. One URL per page

- Pick one version of your domain: with or without www, always https. Redirect the others with a 301.
- Add a **canonical tag** on every page pointing to its own preferred URL.
- Watch for duplicates from tracking parameters, trailing slashes and uppercase letters.

## 5. Is the site fast and stable?

Google's Core Web Vitals measure real user experience. The thresholds for a "good" rating are:

- **LCP** (largest content loads) at or under 2.5 seconds
- **INP** (responds to clicks and taps) at or under 200 milliseconds
- **CLS** (layout does not jump) at or under 0.1

The usual fixes: compress and resize images, serve modern formats like WebP or AVIF, set width and height on images, lazy load below the fold, and cut third party scripts you do not need. Every chat widget, tracker and font has a cost.

## 6. Does it work properly on a phone?

Google indexes the mobile version of your site. Open every key page on a real phone. Check that text is readable without zooming, buttons are easy to tap, and nothing overflows sideways.

## 7. Are there broken links and redirect chains?

Run a free crawler on your site. Fix 404s on internal links and collapse chains like A to B to C into a single redirect from A to C.

## Your task for today

Run checks 1 to 4 now. They take about an hour and catch the problems that stop ranking entirely. Schedule speed and mobile fixes with whoever owns the website this week.

Tomorrow: on page SEO. The anatomy of a page that ranks, from the title tag to the last internal link.

## FAQ

**What are the most important technical SEO checks?**

Make sure pages are indexable (no accidental noindex or robots.txt blocks), submit a clean XML sitemap, use one canonical URL per page, keep Core Web Vitals in the good range, and make sure the mobile version shows the same content as desktop.

**Does site speed affect SEO rankings?**

Yes, as part of Google's page experience signals, though relevance still matters more. Speed matters even more for conversion: slow pages lose visitors before they read a word.

---

**Tomorrow, Dec 5:** The Anatomy of a Page That Ranks: On Page SEO From Title to Footer

Read this post with its checklist on the web: [syedcreates.com/thirtydays/dec-04-technical-seo-checklist](https://syedcreates.com/thirtydays/dec-04-technical-seo-checklist)

If this was useful, forward it to one person on your team. And if you want this built for your company, [book a call](https://syedcreates.com/schedule-meeting).