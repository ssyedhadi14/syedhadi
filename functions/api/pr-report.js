// Created by: Claude
// Date: 2026-12-01
// Purpose: Cloudflare Pages Function for /api/pr-report. Emails the visitor their Australia PR points or Canada CRS
//          report from /pr-points-calculator through Brevo (transactional API). Same secrets as /api/salary-report.
// Owner: Syed Hadi
//
// Environment variables (Cloudflare Pages > Settings > Variables and secrets):
//   BREVO_API_KEY        required. Brevo v3 API key.
//   REPORT_SENDER_EMAIL  optional. A sender verified in Brevo. Default: ssyedhadi14@gmail.com
//   REPORT_SENDER_NAME   optional. Default: Syed Hadi
//   REPORT_REPLY_TO      optional. Default: ssyedhadi14@gmail.com
//   REPORT_BCC           optional. Comma separated addresses that get a copy. Default: none

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const hits = new Map();

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' },
  });
}
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
function clean(s, max) {
  return String(s ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, max);
}
function list(a, n, max) {
  return (Array.isArray(a) ? a : []).slice(0, n).map((x) => clean(x, max)).filter(Boolean);
}

export async function onRequestPost({ request, env }) {
  const key = env.BREVO_API_KEY;
  if (!key) return json(503, { ok: false, error: 'Email is not set up yet on this site.' });

  const ip = request.headers.get('cf-connecting-ip') || 'anon';
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < 10 * 60 * 1000);
  if (recent.length >= 5) return json(429, { ok: false, error: 'Too many reports from this connection. Try again in a few minutes.' });
  recent.push(now);
  hits.set(ip, recent);

  let data;
  try { data = await request.json(); } catch (e) { return json(400, { ok: false, error: 'Bad request body.' }); }
  const email = clean(data.email, 200).toLowerCase();
  const name = clean(data.name, 60);
  if (!EMAIL_RE.test(email)) return json(400, { ok: false, error: 'Enter a valid email address.' });
  const r = data.report || {};
  const country = r.country === 'Canada' ? 'Canada' : r.country === 'Australia' ? 'Australia' : null;
  if (!country) return json(400, { ok: false, error: 'Run the calculator first.' });

  const headline = clean(r.headline, 80);
  const rec = clean(r.recommendation, 120);
  const why = clean(r.why, 600);
  const lines = list(r.lines, 8, 300);
  const breakdown = list(r.breakdown, 14, 120);
  const tips = list(r.tips, 8, 300);
  const occ = clean(r.occupation, 80);
  const hash = country === 'Canada' ? 'canada' : 'australia';
  const link = `https://syedcreates.com/pr-points-calculator#${hash}`;
  const first = name ? esc(name.split(' ')[0]) : 'there';
  const official = country === 'Canada'
    ? [['Express Entry (IRCC)', 'https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry.html'],
       ['Official CRS tool', 'https://www.cic.gc.ca/english/immigrate/skilled/crs-tool.asp'],
       ['Rounds of invitations', 'https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html']]
    : [['SkillSelect (Home Affairs)', 'https://immi.homeaffairs.gov.au/visas/working-in-australia/skillselect'],
       ['Official points table', 'https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/skilled-independent-189/points-table'],
       ['Invitation rounds', 'https://immi.homeaffairs.gov.au/visas/working-in-australia/skillselect/invitation-rounds']];

  const li = (arr) => arr.map((x) => `<li style="margin:0 0 6px">${esc(x)}</li>`).join('');
  const html = `<!doctype html><html><body style="margin:0;background:#f6f5fb;font-family:Verdana,Geneva,sans-serif;color:#141228">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="100%" style="max-width:600px;background:#ffffff;border-radius:16px;overflow:hidden">
<tr><td style="background:#5b3df5;padding:24px 28px;color:#fff;font-family:Verdana,Geneva,sans-serif"><div style="font-size:12px;letter-spacing:1px;text-transform:uppercase;opacity:.85">${country} PR points report</div><div style="font-size:24px;font-weight:bold;margin-top:6px">${esc(headline)}</div></td></tr>
<tr><td style="padding:24px 28px;font-size:14px;line-height:1.6;font-family:Verdana,Geneva,sans-serif">
<p style="margin:0 0 14px">Hi ${first},</p>
<p style="margin:0 0 14px">Here is the report from the PR points calculator${occ ? ` for <b>${esc(occ)}</b>` : ''}.</p>
<div style="background:#f3f0ff;border-radius:12px;padding:14px 16px;margin:0 0 18px"><div style="font-size:12px;color:#6b6b82;text-transform:uppercase;letter-spacing:1px">Our pick for you</div><div style="font-size:17px;font-weight:bold;margin:4px 0 6px">${esc(rec)}</div><div>${esc(why)}</div></div>
<p style="margin:0 0 6px;font-weight:bold">${country === 'Canada' ? 'Programs' : 'Subclasses'}</p><ul style="margin:0 0 16px;padding-left:18px">${li(lines)}</ul>
<p style="margin:0 0 6px;font-weight:bold">Points breakdown</p><ul style="margin:0 0 16px;padding-left:18px">${li(breakdown)}</ul>
${tips.length ? `<p style="margin:0 0 6px;font-weight:bold">Fastest ways to add points</p><ul style="margin:0 0 16px;padding-left:18px">${li(tips)}</ul>` : ''}
<p style="margin:0 0 18px"><a href="${link}" style="display:inline-block;background:#5b3df5;color:#fff;text-decoration:none;padding:12px 18px;border-radius:10px;font-weight:bold">Reopen the calculator</a></p>
<p style="margin:0 0 6px;font-weight:bold">Official sources</p><ul style="margin:0 0 16px;padding-left:18px">${official.map(([t, u]) => `<li style="margin:0 0 6px"><a href="${u}" style="color:#5b3df5">${esc(t)}</a></li>`).join('')}</ul>
<p style="margin:0;color:#6b6b82;font-size:12px">An estimate for planning, not migration advice. Rules and cut-offs change; confirm with the official pages above or a registered migration agent (Australia) or licensed consultant (Canada). You asked for this one email from syedcreates.com. There is no list to unsubscribe from.</p>
</td></tr>
<tr><td style="padding:16px 28px;background:#f6f5fb;font-size:12px;color:#6b6b82;font-family:Verdana,Geneva,sans-serif">Syed Hadi &middot; Bengaluru &middot; <a href="https://syedcreates.com" style="color:#5b3df5">syedcreates.com</a></td></tr>
</table></td></tr></table></body></html>`;
  const text = `Hi ${name ? name.split(' ')[0] : 'there'},\n\n${country} PR points report: ${headline}\nOur pick: ${rec}\n${why}\n\n${lines.join('\n')}\n\nBreakdown:\n${breakdown.join('\n')}\n\n${tips.length ? 'Fastest ways to add points:\n' + tips.join('\n') + '\n\n' : ''}Reopen: ${link}\n\nAn estimate for planning, not migration advice.\nSyed Hadi, syedcreates.com`;

  const senderEmail = env.REPORT_SENDER_EMAIL || 'ssyedhadi14@gmail.com';
  const senderName = env.REPORT_SENDER_NAME || 'Syed Hadi';
  const replyTo = env.REPORT_REPLY_TO || 'ssyedhadi14@gmail.com';
  const bcc = String(env.REPORT_BCC || '').split(',').map((x) => x.trim()).filter((x) => EMAIL_RE.test(x));
  const payload = {
    sender: { name: senderName, email: senderEmail },
    to: [{ email, name: name || undefined }],
    replyTo: { email: replyTo, name: senderName },
    subject: `Your ${country} PR points report: ${headline}`.replace(/[\r\n]/g, ' ').slice(0, 150),
    htmlContent: html,
    textContent: text,
    tags: ['pr-calculator', country.toLowerCase()],
  };
  if (bcc.length) payload.bcc = bcc.map((e) => ({ email: e }));

  try {
    const res = await fetch('https://api.brevo.com/v3/smtp/email', {
      method: 'POST',
      headers: { 'api-key': key, 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      console.error('brevo error', res.status, (await res.text()).slice(0, 300));
      return json(502, { ok: false, error: 'The mail service rejected the message.' });
    }
    return json(200, { ok: true });
  } catch (err) {
    console.error('send failed', err && err.message);
    return json(502, { ok: false, error: 'Could not reach the mail service.' });
  }
}

export function onRequest() {
  return json(405, { ok: false, error: 'Use POST.' });
}
