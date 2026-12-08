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
//   GET    /api/ielts/admin      header x-admin-key         learner summary (JSON, or ?format=csv)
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

const DEFAULT_CLIENT_ID = '246080433819-j1n25g5d6vsukt3r7lpk3ff1higl50m1.apps.googleusercontent.com';
const clientIdOf = (env) => env.GOOGLE_CLIENT_ID || DEFAULT_CLIENT_ID;

const SESSION_TTL = 60 * 60 * 24 * 30;
const COOKIE = 'ix_sid';
const MAX_BYTES = 64 * 1024;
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
  const out = { lessons: {}, plan: {}, drills: {}, results: [], track: null, trackStart: {} };
  if (!p || typeof p !== 'object') return out;
  const key = (k) => typeof k === 'string' && /^[a-z0-9:_-]{1,40}$/i.test(k);
  for (const [k, v] of Object.entries(p.lessons || {}).slice(0, 100)) if (key(k) && v === true) out.lessons[k] = true;
  for (const [k, v] of Object.entries(p.plan || {}).slice(0, 400)) if (key(k) && v === true) out.plan[k] = true;
  for (const [k, v] of Object.entries(p.drills || {}).slice(0, 40)) if (key(k) && Number.isFinite(v)) out.drills[k] = Math.max(0, Math.min(100, Math.round(v)));
  if (['fast', 'medium', 'slow'].includes(p.track)) out.track = p.track;
  for (const [k, v] of Object.entries(p.trackStart || {})) if (['fast', 'medium', 'slow'].includes(k) && Number.isFinite(v)) out.trackStart[k] = v;
  const skills = ['listening', 'reading', 'writing', 'speaking'];
  out.results = (Array.isArray(p.results) ? p.results : []).slice(-300).filter((r) => r && skills.includes(r.skill) && Number.isFinite(r.band) && Number.isFinite(r.date)).map((r) => ({
    skill: r.skill,
    label: String(r.label || '').slice(0, 60),
    band: Math.max(0, Math.min(9, Math.round(r.band * 2) / 2)),
    raw: Number.isFinite(r.raw) ? Math.max(0, Math.min(40, Math.round(r.raw))) : null,
    of: Number.isFinite(r.of) ? Math.round(r.of) : null,
    date: Math.round(r.date),
  }));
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
    email: rec.profile?.email, name: rec.profile?.name, track: p.track, day: day && len ? Math.min(day, len) + '/' + len : null,
    trackTasksDone: ticks, lessons: Object.keys(p.lessons || {}).length, attempts: (p.results || []).length,
    listening: best.listening ?? null, reading: best.reading ?? null, writing: best.writing ?? null, speaking: best.speaking ?? null,
    joined: rec.created ? new Date(rec.created).toISOString().slice(0, 10) : null, lastActive: rec.updated ? new Date(rec.updated).toISOString().slice(0, 10) : null,
  };
}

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
      await env.CR_KV.delete('ielts:u:' + u.sub);
      await env.CR_KV.delete('ielts:s:' + u.sid);
      return json(200, { ok: true }, { 'Set-Cookie': setCookie('', 0) });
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

    return json(404, { ok: false, error: 'Not found' });
  } catch (e) {
    return json(500, { ok: false, error: 'Something went wrong.' });
  }
}
