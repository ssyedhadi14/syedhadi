# syedcreates.com: instructions for Claude

Owner: Syed Hadi (GitHub: ssyedhadi14). Live site: https://syedcreates.com

## Deploying
- The live site is built by Cloudflare Pages from the `cloudflare` branch. `master` is an old 2019 branch; never target it.
- Pushing or merging to `cloudflare` publishes to production.

## Merging: standing approval from the owner (given 14 Dec 2026)
The owner wants changes merged without asking for approval each time. For every change:
1. Work on a new branch made from the latest `origin/cloudflare`.
2. Run `python3 build/audit_seo_geo.py` and `python3 build/audit_deep.py`. Fix anything that drops a page below 100 or adds a deep-audit issue.
3. Push the branch and open a pull request into `cloudflare` with a clear summary.
4. Wait for the **Cloudflare Pages** check on the branch to succeed (`gh api repos/ssyedhadi14/syedhadi/commits/<branch>/check-runs`).
5. Merge the pull request yourself (merge commit), delete the branch, then confirm the change is live.

Stop and ask the owner instead of merging when:
- the Cloudflare Pages check fails or never reports,
- an audit fails and cannot be fixed,
- the change deletes or moves pages, rewrites URLs or redirects, touches secrets, KV data or account deletion, or changes who can sign in or pay,
- the pull request has conflicts with `cloudflare`.

Tell the owner afterwards what was merged, with the pull request link.

## Site conventions
- Pages are built by scripts in `build/` and the HTML in `site/` is committed. When a builder exists, change the builder and the HTML together so a rebuild keeps the change.
- After content changes: `python3 build/llms_build.py` (llms.txt) and update `site/sitemap.xml` lastmod for changed pages.
- No em or en dashes in page copy. Plain, specific English.
- Every builder and new script starts with a header: Created by, Date, Purpose, Owner, Usage.
