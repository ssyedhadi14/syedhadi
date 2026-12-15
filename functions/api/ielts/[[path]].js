// Created by: Claude
// Date: 2026-12-08
// Purpose: Cloudflare Pages Function for /api/ielts/*. Google sign-in and cloud progress sync for the free IELTS
//          portal at /ielts. Verifies the Google ID token (Sign in with Google), keeps a 30-day session in KV,
//          and stores each learner's progress (track, lessons, ticks, results) under their Google account id.
// Owner: Syed Hadi
//
// Routes
//   GET    /api/ielts/config     -> { clientId }            public Google client id, null until configured
//   POST   /api/ielts/login      { credential }             verify Google ID token, start session, return user + progress
//   GET    /api/ielts/me                                    current user + progress, 401 if signed out
//   PUT    /api/ielts/progress   { progress }               save progress (signed in)
//   POST   /api/ielts/logout                                end session
//   DELETE /api/ielts/account                               delete this learner's stored data and session
//   GET    /api/ielts/tef                                   TEF Canada progress for /tef (signed in, same session)
//   PUT    /api/ielts/tef        { progress }               save TEF Canada progress
//   DELETE /api/ielts/tef                                   delete TEF Canada progress only
//   GET    /api/ielts/rajab                                 Rajab dhikr counts for /rajab (signed in, same session)
//   PUT    /api/ielts/rajab      { progress }               save Rajab counts (merged per day, newest edit wins)
//   DELETE /api/ielts/rajab                                 delete Rajab counts only
//   GET|PUT|DELETE /api/ielts/shaban                        Sha'ban amaal tracker for /shaban (same shape and merge as rajab)
//   GET|PUT|DELETE /api/ielts/ramadhan                      Ramadan amaal tracker for /ramadhan (same shape and merge as rajab)
//   GET    /api/ielts/admin      header x-admin-key         learner summary (JSON, or ?format=csv)
//   POST   /api/ielts/assess/writing   { task1, task2 }     AI marks both tasks, saves a report, returns it
//   POST   /api/ielts/transcribe       raw audio body       speech to text for one Speaking part (audio is not stored)
//   POST   /api/ielts/assess/speaking  { parts }            AI marks the transcripts, saves a report
//   POST   /api/ielts/assess/objective { skill, raw, ... }  AI insights on Listening or Reading mistakes
//   GET    /api/ielts/report/<id>                           one saved AI report (owner only)
//   GET    /api/ielts/coach   POST /api/ielts/coach         last or fresh AI coach summary of the whole history
//   All routes except config and login need a signed-in session. AI routes have per-learner daily limits.
//
// Paywall (added 2026-12-09). One-time ₹99 unlock per exam (ielts, tef), paid through Polar like /skill-pack.
//   GET    /api/ielts/pay/config               -> { enabled, price, mrp, currency } per product (public)
//   GET    /api/ielts/pay/status?product=ielts -> { enabled, paid }          (signed in)
//   POST   /api/ielts/pay/checkout { product } -> { url }  creates a Polar checkout tied to the Google account
//   POST   /api/ielts/pay/verify { product, checkoutId? } -> { paid }  confirms with Polar, stores the unlock
//   The paywall stays OFF for a product until POLAR_ACCESS_TOKEN and its POLAR_PRODUCT_<EXAM> id are set, so
//   deploying this changes nothing until Polar is configured. When ON, IELTS AI marking also needs the unlock.
//   Variables: POLAR_ACCESS_TOKEN (secret, Polar org access token with checkouts:write, checkouts:read)
//              POLAR_PRODUCT_IELTS, POLAR_PRODUCT_TEF (Polar product ids), POLAR_SERVER=sandbox (optional, for tests)
//              PAYWALL_PRICE (default 99), PAYWALL_MRP (default 399), PAYWALL_CURRENCY (default ₹)
//              PAYWALL_FREE_EMAILS (optional, comma separated Google emails that always have access)
//   KV: pay:<exam>:<googleSub> -> { checkoutId, email, date }   pay:pending:<exam>:<googleSub> -> [checkoutIds]
//
// Bindings and variables (wrangler.toml / Pages dashboard)
//   CR_KV               KV namespace (shared, keys prefixed "ielts:")
//   GOOGLE_CLIENT_ID    OAuth 2.0 Web client id from Google Cloud Console (public value)
//                       (falls back to DEFAULT_CLIENT_ID below; the id is public, not a secret)
//   IELTS_ADMIN_KEY     secret, optional. Enables /api/ielts/admin
//
// KV keys
//   ielts:s:<sessionId>  -> { sub, email, name, picture }        TTL 30 days
//   ielts:u:<googleSub>  -> { profile, progress, created, updated }
//   ielts:r:<sub>:<rid>  -> AI report (feedback, criteria, the learner's writing or transcript)
//   ielts:c:<sub>        -> last AI coach summary
//   ielts:q:<sub>:<day>  -> AI usage counters for the day, TTL 2 days
//   tef:u:<googleSub>    -> { profile, progress, created, updated }   TEF Canada scores, plan ticks, videos (added 2026-12-09)
//   rajab:u:<googleSub>  -> { profile, progress, created, updated }   Rajab dhikr counts per Hijri year and day (added 2026-12-14)
//   shaban:u:<googleSub>, ramadhan:u:<googleSub> -> same shape, one count per tracker item (added 2026-12-15)

import { markWritingTask, markSpeaking, objectiveInsights, coachInsights, transcribe, roundBand, clampBand } from '../../../lib/ielts-ai.mjs';

const DEFAULT_CLIENT_ID = '246080433819-j1n25g5d6vsukt3r7lpk3ff1higl50m1.apps.googleusercontent.com';
const clientIdOf = (env) => env.GOOGLE_CLIENT_ID || DEFAULT_CLIENT_ID;

const SESSION_TTL = 60 * 60 * 24 * 30;
const COOKIE = 'ix_sid';
const MAX_BYTES = 96 * 1024;
const MAX_AUDIO = 6 * 1024 * 1024;
const LIMITS = { writing: 12, transcribe: 40, speaking: 10, objective: 40, coach: 20 };
const ALLOWED_ORIGINS = [/^https:\/\/syedcreates\.com$/, /^https:\/\/www\.syedcreates\.com$/, /^https:\/\/[a-z0-9-]+\.syedcreates\.pages\.dev$/, /^https:\/\/syedcreates\.pages\.dev$/, /^http:\/\/localhost(:\d+)?$/];
let jwksCache = { at: 0, keys: [] };
const loginHits = new Map();

function json(status, body, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', ...extra },
  });
}
function cookieOf(request, name) {
  const m = (request.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
  return m ? decodeURIComponent(m[1]) : null;
}
function setCookie(value, maxAge) {
  return `${COOKIE}=${value}; Path=/api/ielts; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
}
function originOk(request) {
  const o = request.headers.get('origin');
  if (!o) return true; // same-origin GETs and some browsers omit Origin; cookies are SameSite=Lax
  return ALLOWED_ORIGINS.some((re) => re.test(o));
}
function b64urlToBytes(s) {
  s = s.replace(/-/g, '+').replace(/_/g, '/');
  while (s.length % 4) s += '=';
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}
function b64urlJson(s) { return JSON.parse(new TextDecoder().decode(b64urlToBytes(s))); }
function randomId() {
  const b = new Uint8Array(32);
  crypto.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, '0')).join('');
}

async function googleKeys() {
  if (Date.now() - jwksCache.at < 60 * 60 * 1000 && jwksCache.keys.length) return jwksCache.keys;
  const r = await fetch('https://www.googleapis.com/oauth2/v3/certs', { cf: { cacheTtl: 3600 } });
  if (!r.ok) throw new Error('Could not load Google signing keys');
  const j = await r.json();
  jwksCache = { at: Date.now(), keys: j.keys || [] };
  return jwksCache.keys;
}

async function verifyGoogleToken(token, clientId) {
  const parts = String(token || '').split('.');
  if (parts.length !== 3) throw new Error('Malformed token');
  const header = b64urlJson(parts[0]);
  const payload = b64urlJson(parts[1]);
  if (header.alg !== 'RS256') throw new Error('Unexpected algorithm');
  const jwk = (await googleKeys()).find((k) => k.kid === header.kid);
  if (!jwk) throw new Error('Unknown signing key');
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64urlToBytes(parts[2]), new TextEncoder().encode(parts[0] + '.' + parts[1]));
  if (!ok) throw new Error('Bad signature');
  const now = Math.floor(Date.now() / 1000);
  if (payload.aud !== clientId) throw new Error('Token is for another app');
  if (payload.iss !== 'accounts.google.com' && payload.iss !== 'https://accounts.google.com') throw new Error('Bad issuer');
  if (!payload.exp || payload.exp < now - 60) throw new Error('Token expired');
  if (!payload.sub) throw new Error('No subject');
  return payload;
}

// Keep stored progress small and well formed whatever the client sends.
function sanitizeProgress(p) {
  const out = { lessons: {}, plan: {}, drills: {}, results: [], track: null, trackStart: {}, target: null };
  if (!p || typeof p !== 'object') return out;
  const key = (k) => typeof k === 'string' && /^[a-z0-9:_-]{1,40}$/i.test(k);
  for (const [k, v] of Object.entries(p.lessons || {}).slice(0, 100)) if (key(k) && v === true) out.lessons[k] = true;
  for (const [k, v] of Object.entries(p.plan || {}).slice(0, 400)) if (key(k) && v === true) out.plan[k] = true;
  for (const [k, v] of Object.entries(p.drills || {}).slice(0, 40)) if (key(k) && Number.isFinite(v)) out.drills[k] = Math.max(0, Math.min(100, Math.round(v)));
  if (['fast', 'medium', 'slow'].includes(p.track)) out.track = p.track;
  if (Number.isFinite(p.target) && p.target >= 4 && p.target <= 9) out.target = Math.round(p.target * 2) / 2;
  for (const [k, v] of Object.entries(p.trackStart || {})) if (['fast', 'medium', 'slow'].includes(k) && Number.isFinite(v)) out.trackStart[k] = v;
  const skills = ['listening', 'reading', 'writing', 'speaking'];
  out.results = (Array.isArray(p.results) ? p.results : []).slice(-300).filter((r) => r && skills.includes(r.skill) && Number.isFinite(r.band) && Number.isFinite(r.date)).map((r) => ({
    skill: r.skill,
    label: String(r.label || '').slice(0, 60),
    band: Math.max(0, Math.min(9, Math.round(r.band * 2) / 2)),
    raw: Number.isFinite(r.raw) ? Math.max(0, Math.min(40, Math.round(r.raw))) : null,
    of: Number.isFinite(r.of) ? Math.round(r.of) : null,
    date: Math.round(r.date),
    ...(typeof r.rid === 'string' && /^[a-f0-9]{24}$/.test(r.rid) ? { rid: r.rid } : {}),
    ...(['ai', 'self', 'auto'].includes(r.src) ? { src: r.src } : {}),
    ...(r.crit && typeof r.crit === 'object' ? { crit: Object.fromEntries(Object.entries(r.crit).filter(([k, v]) => /^[a-z0-9]{2,3}$/.test(k) && Number.isFinite(v)).slice(0, 8).map(([k, v]) => [k, clampBand(v)])) } : {}),
  }));
  return out;
}

// TEF Canada progress (/tef): saved scores out of 699, plan ticks, watched videos, downloaded cheat sheets, test date.
function sanitizeTef(p) {
  const out = { scores: [], plan: {}, videos: {}, sheets: {}, testDate: null };
  if (!p || typeof p !== 'object') return out;
  const sc = (v) => (Number.isInteger(v) && v >= 0 && v <= 699 ? v : null);
  out.scores = (Array.isArray(p.scores) ? p.scores : []).slice(-200).filter((r) => r && Number.isFinite(r.date)).map((r) => ({
    date: Math.round(r.date), kind: r.kind === 'real' ? 'real' : 'mock', co: sc(r.co), ce: sc(r.ce), ee: sc(r.ee), eo: sc(r.eo),
  })).filter((r) => r.co !== null || r.ce !== null || r.ee !== null || r.eo !== null);
  for (const [k, v] of Object.entries(p.plan || {}).slice(0, 100)) if (/^(w|co|ce|ee|eo):\d{1,2}$/.test(k) && v === true) out.plan[k] = true;
  for (const [k, v] of Object.entries(p.videos || {}).slice(0, 100)) if (/^[\w-]{11}$/.test(k) && v === true) out.videos[k] = true;
  for (const [k, v] of Object.entries(p.sheets || {})) if (['co', 'ce', 'ee', 'eo'].includes(k) && v === true) out.sheets[k] = true;
  if (typeof p.testDate === 'string' && /^20\d\d-\d\d-\d\d$/.test(p.testDate)) out.testDate = p.testDate;
  return out;
}

// Rajab dhikr progress (/rajab), added 2026-12-14.
// { years: { "1448": { offset: -2..2, days: { "1".."30": { c: [six counts], t: ms } } } } }
// Six counts: declaration of faith, seeking forgiveness, forgiveness and repentance, daytime and nighttime
// repentance, Surah al-Tawhid. Each day carries its last edit time so two devices merge day by day.
const RAJAB_MAX = [34, 34, 14, 70, 70, 34];
function sanitizeRajabYear(y) {
  const out = { offset: 0, days: {} };
  if (!y || typeof y !== 'object') return out;
  if (Number.isInteger(y.offset) && y.offset >= -2 && y.offset <= 2) out.offset = y.offset;
  if (Number.isFinite(y.ot)) out.ot = Math.round(y.ot);
  for (const [d, v] of Object.entries(y.days || {})) {
    if (!/^([1-9]|[12]\d|30)$/.test(d) || !v || !Array.isArray(v.c) || !Number.isFinite(v.t)) continue;
    out.days[d] = { c: RAJAB_MAX.map((m, i) => (Number.isInteger(v.c[i]) ? Math.max(0, Math.min(m, v.c[i])) : 0)), t: Math.round(v.t) };
  }
  return out;
}
function sanitizeRajab(p) {
  const out = { years: {} };
  if (!p || typeof p !== 'object' || !p.years || typeof p.years !== 'object') return out;
  for (const [yr, y] of Object.entries(p.years).slice(0, 10)) if (/^1[45]\d\d$/.test(yr)) out.years[yr] = sanitizeRajabYear(y);
  return out;
}
// Newest edit wins, day by day, so counts made offline on a phone and a laptop both survive.
function mergeRajab(a, b) {
  const out = { years: {} };
  for (const yr of new Set([...Object.keys(a.years), ...Object.keys(b.years)])) {
    const x = a.years[yr] || { offset: 0, days: {} }, y = b.years[yr] || { offset: 0, days: {} };
    const days = { ...x.days };
    for (const [d, v] of Object.entries(y.days)) if (!days[d] || v.t >= days[d].t) days[d] = v;
    const yNewer = (y.ot || 0) >= (x.ot || 0);
    out.years[yr] = { offset: yNewer ? y.offset : x.offset, ot: Math.max(x.ot || 0, y.ot || 0), days };
  }
  return out;
}

// Sha'ban and Ramadan trackers (/shaban, /ramadhan), added 2026-12-15. Same record shape as Rajab, but each page
// has its own item list; the numbers are each item's daily maximum (1 = a tick box). Keep in step with
// build/sacred_months_page.py, which writes the same lists into the pages.
const MONTH_MAX = {
  shaban: [70, 70, 34, 100, 1, 1, 1, 1, 1, 1, 1, 1, 1],
  ramadhan: [1, 5, 5, 1, 1, 1, 1, 2, 70, 100, 1, 1, 1, 1, 1, 1, 1, 1],
};
function sanitizeMonth(p, max) {
  const out = { years: {} };
  if (!p || typeof p !== 'object' || !p.years || typeof p.years !== 'object') return out;
  for (const [yr, y] of Object.entries(p.years).slice(0, 10)) {
    if (!/^1[45]\d\d$/.test(yr) || !y || typeof y !== 'object') continue;
    const o = { offset: 0, days: {} };
    if (Number.isInteger(y.offset) && y.offset >= -2 && y.offset <= 2) o.offset = y.offset;
    if (Number.isFinite(y.ot)) o.ot = Math.round(y.ot);
    for (const [d, v] of Object.entries(y.days || {})) {
      if (!/^([1-9]|[12]\d|30)$/.test(d) || !v || !Array.isArray(v.c) || !Number.isFinite(v.t)) continue;
      o.days[d] = { c: max.map((m, i) => (Number.isInteger(v.c[i]) ? Math.max(0, Math.min(m, v.c[i])) : 0)), t: Math.round(v.t) };
    }
    out.years[yr] = o;
  }
  return out;
}

async function sessionUser(request, env) {
  const sid = cookieOf(request, COOKIE);
  if (!sid || !/^[a-f0-9]{64}$/.test(sid)) return null;
  const s = await env.CR_KV.get('ielts:s:' + sid, 'json');
  return s ? { sid, ...s } : null;
}

function summary(rec) {
  const p = rec.progress || {};
  const best = {};
  for (const r of p.results || []) best[r.skill] = Math.max(best[r.skill] ?? 0, r.band);
  const start = p.track && p.trackStart ? p.trackStart[p.track] : null;
  const len = { fast: 5, medium: 10, slow: 30 }[p.track] || null;
  const day = start ? Math.floor((Date.now() - start) / 86400000) + 1 : null;
  const ticks = Object.keys(p.plan || {}).filter((k) => p.track && k.startsWith(p.track + ':')).length;
  return {
    email: rec.profile?.email, name: rec.profile?.name, target: p.target ?? null, aiMarked: (p.results || []).filter((r) => r.src === 'ai').length, track: p.track, day: day && len ? Math.min(day, len) + '/' + len : null,
    trackTasksDone: ticks, lessons: Object.keys(p.lessons || {}).length, attempts: (p.results || []).length,
    listening: best.listening ?? null, reading: best.reading ?? null, writing: best.writing ?? null, speaking: best.speaking ?? null,
    joined: rec.created ? new Date(rec.created).toISOString().slice(0, 10) : null, lastActive: rec.updated ? new Date(rec.updated).toISOString().slice(0, 10) : null,
  };
}

async function useQuota(env, sub, kind) {
  const day = new Date().toISOString().slice(0, 10);
  const key = `ielts:q:${sub}:${day}`;
  const q = (await env.CR_KV.get(key, 'json')) || {};
  if ((q[kind] || 0) >= LIMITS[kind]) return false;
  q[kind] = (q[kind] || 0) + 1;
  await env.CR_KV.put(key, JSON.stringify(q), { expirationTtl: 60 * 60 * 48 });
  return true;
}
function rid() { return randomId().slice(0, 24); }
async function saveReport(env, sub, report) {
  const id = rid();
  report.id = id; report.date = Date.now();
  await env.CR_KV.put(`ielts:r:${sub}:${id}`, JSON.stringify(report), { metadata: { skill: report.skill, band: report.band ?? null, date: report.date } });
  return report;
}
/* ---------- paywall (Polar) ---------- */
const EXAMS = { ielts: 'IELTS', tef: 'TEF Canada' };
const polarBase = (env) => (env.POLAR_SERVER === 'sandbox' ? 'https://sandbox-api.polar.sh' : 'https://api.polar.sh');
const productIdOf = (env, exam) => env['POLAR_PRODUCT_' + exam.toUpperCase()] || '';
const payEnabled = (env, exam) => !!(EXAMS[exam] && env.POLAR_ACCESS_TOKEN && productIdOf(env, exam));
function payInfo(env, exam) {
  return { enabled: payEnabled(env, exam), price: Number(env.PAYWALL_PRICE) || 99, mrp: Number(env.PAYWALL_MRP) || 399, currency: env.PAYWALL_CURRENCY || '₹' };
}
function freeEmail(env, email) {
  const list = String(env.PAYWALL_FREE_EMAILS || '').toLowerCase().split(',').map((s) => s.trim()).filter(Boolean);
  return !!email && list.includes(String(email).toLowerCase());
}
async function polar(env, path, opts = {}) {
  const r = await fetch(polarBase(env) + path, {
    ...opts,
    headers: { Authorization: 'Bearer ' + env.POLAR_ACCESS_TOKEN, 'Content-Type': 'application/json', Accept: 'application/json', ...(opts.headers || {}) },
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { const e = new Error('Polar ' + r.status); e.status = r.status; e.body = j; throw e; }
  return j;
}
async function hasPaid(env, exam, u) {
  if (!payEnabled(env, exam)) return true;
  if (freeEmail(env, u.email)) return true;
  return !!(await env.CR_KV.get(`pay:${exam}:${u.sub}`));
}
// A checkout unlocks the exam only if Polar says it succeeded, it is for this exam's product and it was started
// by this same Google account (metadata set server-side when the checkout was created).
async function confirmCheckout(env, exam, u, checkoutId) {
  if (!/^[A-Za-z0-9_-]{8,80}$/.test(String(checkoutId || ''))) return false;
  const c = await polar(env, '/v1/checkouts/' + encodeURIComponent(checkoutId));
  const pid = productIdOf(env, exam);
  const forProduct = c.product_id === pid || (Array.isArray(c.products) && c.products.some((p) => p && p.id === pid));
  if (c.status !== 'succeeded' || !forProduct || !c.metadata || c.metadata.sub !== u.sub || c.metadata.exam !== exam) return false;
  await env.CR_KV.put(`pay:${exam}:${u.sub}`, JSON.stringify({ checkoutId, email: u.email, date: Date.now() }));
  return true;
}

const aiDown = (e) => json(503, { ok: false, error: (e && e.message) || 'AI marking is not available right now.', fallback: true });
const capText = (t, n) => String(t || '').slice(0, n);

export async function onRequest(context) {
  const { request, env, params } = context;
  const route = (params.path || []).join('/');
  const method = request.method;
  if (!env.CR_KV) return json(503, { ok: false, error: 'Storage is not configured.' });
  if (method !== 'GET' && !originOk(request)) return json(403, { ok: false, error: 'Bad origin' });

  try {
    if (route === 'config' && method === 'GET') {
      return json(200, { clientId: clientIdOf(env) }, { 'Cache-Control': 'public, max-age=300' });
    }

    if (route === 'login' && method === 'POST') {
      if (!clientIdOf(env)) return json(503, { ok: false, error: 'Google sign-in is not set up yet.' });
      const ip = request.headers.get('cf-connecting-ip') || 'anon';
      const now = Date.now();
      const recent = (loginHits.get(ip) || []).filter((t) => now - t < 10 * 60 * 1000);
      if (recent.length >= 20) return json(429, { ok: false, error: 'Too many sign-in attempts. Try again soon.' });
      recent.push(now); loginHits.set(ip, recent);

      const body = await request.json().catch(() => ({}));
      let claims;
      try { claims = await verifyGoogleToken(body.credential, clientIdOf(env)); } catch (e) { return json(401, { ok: false, error: 'Sign-in could not be verified: ' + e.message }); }
      const profile = { sub: claims.sub, email: claims.email || '', name: claims.name || claims.given_name || '', picture: claims.picture || '' };
      const ukey = 'ielts:u:' + claims.sub;
      const rec = (await env.CR_KV.get(ukey, 'json')) || { created: now, progress: sanitizeProgress({}) };
      rec.profile = profile; rec.updated = now;
      await env.CR_KV.put(ukey, JSON.stringify(rec));
      const sid = randomId();
      await env.CR_KV.put('ielts:s:' + sid, JSON.stringify(profile), { expirationTtl: SESSION_TTL });
      return json(200, { ok: true, user: profile, progress: rec.progress }, { 'Set-Cookie': setCookie(sid, SESSION_TTL) });
    }

    if (route === 'me' && method === 'GET') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false });
      const rec = (await env.CR_KV.get('ielts:u:' + u.sub, 'json')) || { progress: sanitizeProgress({}) };
      return json(200, { ok: true, user: { sub: u.sub, email: u.email, name: u.name, picture: u.picture }, progress: rec.progress });
    }

    if (route === 'progress' && method === 'PUT') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Signed out' });
      const text = await request.text();
      if (text.length > MAX_BYTES) return json(413, { ok: false, error: 'Progress too large' });
      let body; try { body = JSON.parse(text); } catch (e) { return json(400, { ok: false, error: 'Bad JSON' }); }
      const ukey = 'ielts:u:' + u.sub;
      const rec = (await env.CR_KV.get(ukey, 'json')) || { created: Date.now(), profile: u };
      rec.progress = sanitizeProgress(body.progress);
      rec.updated = Date.now();
      await env.CR_KV.put(ukey, JSON.stringify(rec));
      return json(200, { ok: true, updated: rec.updated });
    }

    if (route === 'logout' && method === 'POST') {
      const u = await sessionUser(request, env);
      if (u) await env.CR_KV.delete('ielts:s:' + u.sid);
      return json(200, { ok: true }, { 'Set-Cookie': setCookie('', 0) });
    }

    if (route === 'account' && method === 'DELETE') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false });
      let cur;
      do {
        const page = await env.CR_KV.list({ prefix: `ielts:r:${u.sub}:`, cursor: cur, limit: 1000 });
        await Promise.all(page.keys.map((k) => env.CR_KV.delete(k.name)));
        cur = page.list_complete ? null : page.cursor;
      } while (cur);
      await env.CR_KV.delete('ielts:c:' + u.sub);
      await env.CR_KV.delete('ielts:u:' + u.sub);
      await env.CR_KV.delete('rajab:u:' + u.sub);
      await env.CR_KV.delete('shaban:u:' + u.sub);
      await env.CR_KV.delete('ramadhan:u:' + u.sub);
      await env.CR_KV.delete('ielts:s:' + u.sid);
      return json(200, { ok: true }, { 'Set-Cookie': setCookie('', 0) });
    }

    if (route === 'tef') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Signed out' });
      const tkey = 'tef:u:' + u.sub;
      const user = { sub: u.sub, email: u.email, name: u.name, picture: u.picture };
      if (method === 'GET') {
        const rec = (await env.CR_KV.get(tkey, 'json')) || {};
        return json(200, { ok: true, user, progress: sanitizeTef(rec.progress) });
      }
      if (method === 'PUT') {
        const text = await request.text();
        if (text.length > MAX_BYTES) return json(413, { ok: false, error: 'Progress too large' });
        let body; try { body = JSON.parse(text); } catch (e) { return json(400, { ok: false, error: 'Bad JSON' }); }
        const rec = (await env.CR_KV.get(tkey, 'json')) || { created: Date.now() };
        rec.profile = user; rec.progress = sanitizeTef(body.progress); rec.updated = Date.now();
        await env.CR_KV.put(tkey, JSON.stringify(rec));
        return json(200, { ok: true, updated: rec.updated });
      }
      if (method === 'DELETE') {
        await env.CR_KV.delete(tkey);
        return json(200, { ok: true });
      }
      return json(405, { ok: false });
    }

    if (route === 'shaban' || route === 'ramadhan') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Signed out' });
      const max = MONTH_MAX[route], mkey = route + ':u:' + u.sub;
      const user = { sub: u.sub, email: u.email, name: u.name, picture: u.picture };
      if (method === 'GET') {
        const rec = (await env.CR_KV.get(mkey, 'json')) || {};
        return json(200, { ok: true, user, progress: sanitizeMonth(rec.progress, max) });
      }
      if (method === 'PUT') {
        const text = await request.text();
        if (text.length > MAX_BYTES) return json(413, { ok: false, error: 'Progress too large' });
        let body; try { body = JSON.parse(text); } catch (e) { return json(400, { ok: false, error: 'Bad JSON' }); }
        const rec = (await env.CR_KV.get(mkey, 'json')) || { created: Date.now() };
        rec.profile = user;
        rec.progress = mergeRajab(sanitizeMonth(rec.progress, max), sanitizeMonth(body.progress, max));
        rec.updated = Date.now();
        await env.CR_KV.put(mkey, JSON.stringify(rec));
        return json(200, { ok: true, updated: rec.updated, progress: rec.progress });
      }
      if (method === 'DELETE') {
        await env.CR_KV.delete(mkey);
        return json(200, { ok: true });
      }
      return json(405, { ok: false });
    }

    if (route === 'rajab') {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Signed out' });
      const rkey = 'rajab:u:' + u.sub;
      const user = { sub: u.sub, email: u.email, name: u.name, picture: u.picture };
      if (method === 'GET') {
        const rec = (await env.CR_KV.get(rkey, 'json')) || {};
        return json(200, { ok: true, user, progress: sanitizeRajab(rec.progress) });
      }
      if (method === 'PUT') {
        const text = await request.text();
        if (text.length > MAX_BYTES) return json(413, { ok: false, error: 'Progress too large' });
        let body; try { body = JSON.parse(text); } catch (e) { return json(400, { ok: false, error: 'Bad JSON' }); }
        const rec = (await env.CR_KV.get(rkey, 'json')) || { created: Date.now() };
        rec.profile = user;
        rec.progress = mergeRajab(sanitizeRajab(rec.progress), sanitizeRajab(body.progress));
        rec.updated = Date.now();
        await env.CR_KV.put(rkey, JSON.stringify(rec));
        return json(200, { ok: true, updated: rec.updated, progress: rec.progress });
      }
      if (method === 'DELETE') {
        await env.CR_KV.delete(rkey);
        return json(200, { ok: true });
      }
      return json(405, { ok: false });
    }

    /* ---------- paywall ---------- */
    if (route === 'pay/config' && method === 'GET') {
      return json(200, { ok: true, ielts: payInfo(env, 'ielts'), tef: payInfo(env, 'tef') }, { 'Cache-Control': 'public, max-age=60' });
    }
    if (route.startsWith('pay/')) {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Please sign in with Google first.' });
      const body = method === 'POST' ? await request.json().catch(() => ({})) : {};
      const exam = String(body.product || new URL(request.url).searchParams.get('product') || '');
      if (!EXAMS[exam]) return json(400, { ok: false, error: 'Unknown product' });
      const info = payInfo(env, exam);

      if (route === 'pay/status' && method === 'GET') {
        return json(200, { ok: true, ...info, paid: await hasPaid(env, exam, u) });
      }
      if (route === 'pay/checkout' && method === 'POST') {
        if (!info.enabled) return json(200, { ok: true, paid: true });
        if (await hasPaid(env, exam, u)) return json(200, { ok: true, paid: true });
        const origin = new URL(request.url).origin;
        let c;
        try {
          c = await polar(env, '/v1/checkouts/', {
            method: 'POST',
            body: JSON.stringify({
              products: [productIdOf(env, exam)],
              success_url: `${origin}/${exam}?checkout_id={CHECKOUT_ID}`,
              customer_email: u.email || undefined,
              customer_name: u.name || undefined,
              metadata: { sub: u.sub, exam },
            }),
          });
        } catch (e) { return json(502, { ok: false, error: 'Checkout could not start. Please try again in a minute.' }); }
        const pkey = `pay:pending:${exam}:${u.sub}`;
        const pend = ((await env.CR_KV.get(pkey, 'json')) || []).concat(c.id).slice(-10);
        await env.CR_KV.put(pkey, JSON.stringify(pend), { expirationTtl: 60 * 60 * 24 * 30 });
        return json(200, { ok: true, url: c.url });
      }
      if (route === 'pay/verify' && method === 'POST') {
        if (await hasPaid(env, exam, u)) return json(200, { ok: true, paid: true });
        // Check the checkout from the return URL, else any checkout this account started in the last 30 days.
        const pend = (await env.CR_KV.get(`pay:pending:${exam}:${u.sub}`, 'json')) || [];
        const ids = [...new Set([body.checkoutId, ...pend.slice().reverse()].filter(Boolean))].slice(0, 10);
        for (const id of ids) {
          try { if (await confirmCheckout(env, exam, u, id)) return json(200, { ok: true, paid: true }); } catch (e) { /* try the next one */ }
        }
        return json(200, { ok: true, paid: false });
      }
      return json(404, { ok: false, error: 'Not found' });
    }

    if (route === 'admin' && method === 'GET') {
      const k = request.headers.get('x-admin-key'); // header only, so the key never lands in URLs or logs
      if (!env.IELTS_ADMIN_KEY || !k || k !== env.IELTS_ADMIN_KEY) return json(404, { ok: false });
      const rows = [];
      let cursor;
      do {
        const page = await env.CR_KV.list({ prefix: 'ielts:u:', cursor, limit: 1000 });
        for (const key of page.keys) {
          const rec = await env.CR_KV.get(key.name, 'json');
          if (rec) rows.push(summary(rec));
        }
        cursor = page.list_complete ? null : page.cursor;
      } while (cursor && rows.length < 5000);
      rows.sort((a, b) => String(b.lastActive).localeCompare(String(a.lastActive)));
      if (new URL(request.url).searchParams.get('format') === 'csv') {
        const cols = Object.keys(summary({}));
        const csv = [cols.join(',')].concat(rows.map((r) => cols.map((c) => '"' + String(r[c] ?? '').replace(/"/g, '""') + '"').join(','))).join('\n');
        return new Response(csv, { headers: { 'Content-Type': 'text/csv; charset=utf-8', 'Cache-Control': 'no-store', 'Content-Disposition': 'attachment; filename="ielts-learners.csv"' } });
      }
      return json(200, { ok: true, learners: rows.length, rows });
    }

    /* ---------- AI marking (signed in only) ---------- */
    const aiRoute = route.startsWith('assess/') || route === 'transcribe' || route === 'coach' || route.startsWith('report/');
    if (aiRoute) {
      const u = await sessionUser(request, env);
      if (!u) return json(401, { ok: false, error: 'Please sign in with Google first.' });
      if (!(await hasPaid(env, 'ielts', u))) return json(402, { ok: false, paywall: true, error: 'Unlock the full IELTS course to use AI marking.' });

      if (route.startsWith('report/') && method === 'GET') {
        const id = route.slice(7);
        if (!/^[a-f0-9]{24}$/.test(id)) return json(404, { ok: false });
        const r = await env.CR_KV.get(`ielts:r:${u.sub}:${id}`, 'json');
        return r ? json(200, { ok: true, report: r }) : json(404, { ok: false, error: 'Report not found' });
      }
      if (route === 'coach' && method === 'GET') {
        const c = await env.CR_KV.get('ielts:c:' + u.sub, 'json');
        return json(200, { ok: true, coach: c || null });
      }
      if (method !== 'POST') return json(405, { ok: false });
      if (!env.AI) return json(503, { ok: false, error: 'AI marking is not configured.', fallback: true });

      if (route === 'transcribe') {
        const len = +(request.headers.get('content-length') || 0);
        if (len > MAX_AUDIO) return json(413, { ok: false, error: 'Recording too long. Keep each part under 6 minutes.' });
        if (!(await useQuota(env, u.sub, 'transcribe'))) return json(429, { ok: false, error: 'Daily speaking limit reached. Try again tomorrow.' });
        const buf = new Uint8Array(await request.arrayBuffer());
        if (!buf.length) return json(400, { ok: false, error: 'Empty recording' });
        if (buf.length > MAX_AUDIO) return json(413, { ok: false, error: 'Recording too long.' });
        try { const t = await transcribe(env, buf); return json(200, { ok: true, text: t.text.slice(0, 8000), model: t.model }); }
        catch (e) { return json(503, { ok: false, error: 'We could not turn your recording into text. Please try again.', fallback: true }); }
      }

      const body = await request.json().catch(() => null);
      if (!body) return json(400, { ok: false, error: 'Bad JSON' });

      if (route === 'assess/writing') {
        if (!(await useQuota(env, u.sub, 'writing'))) return json(429, { ok: false, error: 'You have used today\'s AI writing checks. Try again tomorrow.' });
        const t1 = body.task1 || {}, t2 = body.task2 || {};
        try {
          const [a, b] = await Promise.all([markWritingTask(env, 1, t1), markWritingTask(env, 2, t2)]);
          const band = roundBand((a.exact ?? a.band) / 3 + 2 * (b.exact ?? b.band) / 3);
          const report = await saveReport(env, u.sub, {
            skill: 'writing', band, tasks: [a, b],
            texts: { t1: { prompt: capText(t1.prompt, 600), tone: capText(t1.tone, 40), text: capText(t1.text, 6000) }, t2: { prompt: capText(t2.prompt, 700), text: capText(t2.text, 6000) } },
            improvements: [...(b.improvements || []).slice(0, 2), ...(a.improvements || []).slice(0, 1)],
          });
          return json(200, { ok: true, report });
        } catch (e) { return aiDown(e); }
      }

      if (route === 'assess/speaking') {
        if (!(await useQuota(env, u.sub, 'speaking'))) return json(429, { ok: false, error: 'You have used today\'s AI speaking checks. Try again tomorrow.' });
        const parts = (Array.isArray(body.parts) ? body.parts : []).slice(0, 3).map((p, i) => ({
          name: capText(p.name || 'Part ' + (i + 1), 40), seconds: Math.max(0, Math.min(900, +p.seconds || 0)),
          questions: (Array.isArray(p.questions) ? p.questions : []).slice(0, 10).map((q) => capText(q, 240)),
          transcript: capText(p.transcript, 6000),
        }));
        try {
          const r = await markSpeaking(env, parts);
          const report = await saveReport(env, u.sub, { skill: 'speaking', parts, ...r });
          return json(200, { ok: true, report });
        } catch (e) { return aiDown(e); }
      }

      if (route === 'assess/objective') {
        const skill = body.skill === 'reading' ? 'reading' : 'listening';
        if (!(await useQuota(env, u.sub, 'objective'))) return json(429, { ok: false, error: 'Daily AI insight limit reached.' });
        const raw = Math.max(0, Math.min(40, Math.round(+body.raw || 0)));
        const band = clampBand(body.band) ?? 0;
        const wrong = (Array.isArray(body.wrong) ? body.wrong : []).slice(0, 40).map((w) => ({
          q: Math.round(+w.q || 0), type: capText(w.type, 40), cat: capText(w.cat, 30), given: capText(w.given, 80), correct: capText(w.correct, 80),
        }));
        const cats = {}; for (const w of wrong) cats[w.cat] = (cats[w.cat] || 0) + 1;
        try {
          const r = await objectiveInsights(env, skill, raw, band, wrong, cats);
          const report = await saveReport(env, u.sub, { skill, band, raw, of: 40, wrong, cats, ...r });
          return json(200, { ok: true, report });
        } catch (e) { return aiDown(e); }
      }

      if (route === 'coach') {
        if (!(await useQuota(env, u.sub, 'coach'))) return json(429, { ok: false, error: 'Daily coach limit reached. Your last summary is still shown.' });
        const rec = (await env.CR_KV.get('ielts:u:' + u.sub, 'json')) || {};
        const prog = rec.progress || {};
        if (!(prog.results || []).length) return json(400, { ok: false, error: 'Take at least one test first, then the coach can read your results.' });
        const ids = (prog.results || []).filter((r) => r.rid).slice(-8).reverse().map((r) => r.rid);
        const reports = (await Promise.all(ids.map((id) => env.CR_KV.get(`ielts:r:${u.sub}:${id}`, 'json')))).filter(Boolean);
        try {
          const c = await coachInsights(env, prog, reports);
          c.date = Date.now(); c.basedOn = (prog.results || []).length;
          await env.CR_KV.put('ielts:c:' + u.sub, JSON.stringify(c));
          return json(200, { ok: true, coach: c });
        } catch (e) { return aiDown(e); }
      }
      return json(404, { ok: false, error: 'Not found' });
    }

    return json(404, { ok: false, error: 'Not found' });
  } catch (e) {
    return json(500, { ok: false, error: 'Something went wrong.' });
  }
}
