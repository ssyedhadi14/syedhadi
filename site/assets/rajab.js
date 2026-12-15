/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-14
 * Purpose: /rajab daily dhikr tracker. Tap counters for the six daily recitations (256 a day), day by day
 *          through the 30 days of Rajab, with a month view and monthly totals.
 *          Progress is saved in this browser after every tap (localStorage). Optional Google sign-in (the same
 *          session as /ielts and /tef, functions/api/ielts/[[path]].js route "rajab") keeps it in sync across
 *          devices; each day carries its last edit time and the newest edit of a day wins.
 *          The Rajab day comes from the Umm al-Qura calendar in the browser (Intl), shifted by the reader's own
 *          moon sighting setting (-2 to +2 days).
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var API = "/api/ielts/";
  var KEY = "sc-rajab-v1";
  var DAY = 86400000;
  var MAX = [34, 34, 14, 70, 70, 34];
  var DAILY = 256;
  var root = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };
  var app = $("rj-app");
  if (!app) return;
  var cards = [].slice.call(app.querySelectorAll(".rj-item"));

  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function midnight(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return midnight(x); }
  function fmt(d, o) { return d.toLocaleDateString(undefined, o || { weekday: "short", day: "numeric", month: "short" }); }

  /* ---------- Hijri calendar (Umm al-Qura via Intl) ---------- */
  var hf = null;
  try {
    hf = new Intl.DateTimeFormat("en-u-ca-islamic-umalqura", { day: "numeric", month: "numeric", year: "numeric" });
    if (hf.resolvedOptions().calendar.indexOf("islamic") !== 0) hf = null;
  } catch (e) { hf = null; }
  function hijri(d) {
    var o = {};
    hf.formatToParts(d).forEach(function (p) { if (p.type === "day" || p.type === "month" || p.type === "year") o[p.type] = parseInt(p.value, 10); });
    return o;
  }
  // The Rajab to show: the current one, else the next one, else the one just ended (from Shaban on).
  function findRajab(today) {
    if (!hf) return { year: 1448, start: new Date(2026, 11, 10) }; // fallback: 1 Rajab 1448 = 10 Dec 2026 (Umm al-Qura)
    var h = hijri(today), back = h.month >= 7 ? -1 : 1, d = today;
    for (var i = 0; i < 400; i++) {
      var x = hijri(d);
      if (x.month === 7 && x.day === 1) return { year: x.year, start: midnight(d) };
      d = addDays(d, back);
    }
    return { year: 1448, start: new Date(2026, 11, 10) };
  }

  /* ---------- state ---------- */
  var today = midnight(new Date());
  var R = findRajab(today);
  var YR = String(R.year);
  var mem = { years: {} }, canStore = true;
  function blankYear() { return { offset: 0, ot: 0, days: {} }; }
  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) { var j = JSON.parse(raw); if (j && j.years) mem = j; }
      localStorage.setItem(KEY + "-t", "1"); localStorage.removeItem(KEY + "-t");
    } catch (e) { canStore = false; }
    if (!mem.years[YR]) mem.years[YR] = blankYear();
  }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(mem)); canStore = true; } catch (e) { canStore = false; } }
  function Y() { return mem.years[YR]; }
  function start() { return addDays(R.start, Y().offset || 0); }
  function rajabDayOf(d) { return Math.round((midnight(d) - start()) / DAY) + 1; }
  function dateOf(n) { return addDays(start(), n - 1); }
  function counts(n) { var e = Y().days[n]; return e ? e.c.slice() : [0, 0, 0, 0, 0, 0]; }
  function sum(a) { return a.reduce(function (s, v) { return s + v; }, 0); }
  function setCounts(n, c) {
    if (sum(c) === 0) delete Y().days[n]; else Y().days[n] = { c: c, t: Date.now() };
    persist(); queue();
  }

  load();
  var todayN = rajabDayOf(today);
  var sel = Math.min(30, Math.max(1, todayN));

  /* ---------- render ---------- */
  function status(t, cls) { var s = $("rj-sync"); if (s) { s.textContent = t; s.className = "rj-sync" + (cls ? " " + cls : ""); } }
  function savedNote() {
    if (cloud.user) return;
    if (canStore) status("Saved on this device", "ok");
    else status("Your browser is blocking storage, so counts will be lost on reload. Sign in to save them to your account.", "warn");
  }
  function render() {
    todayN = rajabDayOf(today);
    var c = counts(sel), done = sum(c), d = dateOf(sel);
    $("rj-day").textContent = "Day " + sel + " of Rajab";
    $("rj-date").textContent = fmt(d, { weekday: "long", day: "numeric", month: "long" }) + " · " + YR + " AH";
    $("rj-today").hidden = sel === todayN || todayN < 1 || todayN > 30;
    $("rj-prev").disabled = sel <= 1; $("rj-next").disabled = sel >= 30;
    var tag = $("rj-tag");
    tag.textContent = sel === todayN ? "Today" : sel < todayN ? "Past day" : "Upcoming";
    tag.className = "rj-tag " + (sel === todayN ? "on" : "");
    $("rj-total").textContent = done + " / " + DAILY;
    var pct = Math.round(100 * done / DAILY);
    $("rj-pct").textContent = pct + "%";
    $("rj-bar").style.width = pct + "%";
    $("rj-prog").setAttribute("aria-valuenow", String(pct));
    cards.forEach(function (card, i) {
      var v = c[i], m = MAX[i];
      card.querySelector(".rj-n").textContent = v;
      card.querySelector(".rj-of").textContent = "/ " + m;
      card.querySelector(".rj-ring").style.setProperty("--p", (100 * v / m).toFixed(1));
      card.classList.toggle("done", v >= m);
      card.querySelector(".rj-tap").disabled = v >= m;
      card.querySelector(".rj-tap").setAttribute("aria-label", card.getAttribute("data-name") + ": " + v + " of " + m + ". Tap to add one.");
      card.querySelector(".rj-minus").disabled = v <= 0;
    });
    $("rj-done").hidden = done < DAILY;
    var pre = $("rj-pre");
    if (todayN < 1) { pre.hidden = false; pre.textContent = "Rajab " + YR + " begins on " + fmt(start(), { weekday: "long", day: "numeric", month: "long" }) + " (in " + (1 - todayN) + (1 - todayN === 1 ? " day" : " days") + "). You can look through the days now."; }
    else if (todayN > 30) { pre.hidden = false; pre.textContent = "Rajab " + YR + " has ended. Your counts are kept below. May Allah accept them."; }
    else pre.hidden = true;
    renderMonth(); renderTotals(); renderMoon(); savedNote();
  }
  function renderMonth() {
    var g = $("rj-grid"), h = "";
    for (var n = 1; n <= 30; n++) {
      var p = Math.round(100 * sum(counts(n)) / DAILY);
      var cls = "rj-cell" + (n === sel ? " sel" : "") + (n === todayN ? " today" : "") + (p >= 100 ? " full" : p > 0 ? " part" : "") + (n > todayN ? " future" : "");
      h += '<button type="button" class="' + cls + '" data-day="' + n + '" style="--p:' + p + '" aria-label="Day ' + n + ", " + fmt(dateOf(n), { day: "numeric", month: "short" }) + ", " + p + '% done"' + (n === sel ? ' aria-current="date"' : "") + "><b>" + n + "</b><small>" + fmt(dateOf(n), { day: "numeric", month: "short" }) + "</small></button>";
    }
    g.innerHTML = h;
    var full = 0;
    for (n = 1; n <= 30; n++) if (sum(counts(n)) >= DAILY) full++;
    $("rj-fulldays").textContent = full + (full === 1 ? " day" : " days") + " complete";
  }
  function renderTotals() {
    var t = [0, 0, 0, 0, 0, 0], dn = 0, nt = 0;
    for (var n = 1; n <= 30; n++) { var c = counts(n); for (var i = 0; i < 6; i++) t[i] += c[i]; if (c[3] >= 70) dn++; if (c[4] >= 70) nt++; }
    [].forEach.call(document.querySelectorAll("[data-total]"), function (el) {
      var k = el.getAttribute("data-total"), v, goal;
      if (k === "rep") { v = Math.min(dn, nt); goal = 30; el.querySelector(".rj-tv").textContent = dn + (dn === 1 ? " day / " : " days / ") + nt + (nt === 1 ? " night" : " nights"); }
      else { var i = +k; v = t[i]; goal = +el.getAttribute("data-goal"); el.querySelector(".rj-tv").textContent = v.toLocaleString() + " / " + goal.toLocaleString(); }
      el.querySelector(".rj-tb i").style.width = Math.min(100, Math.round(100 * v / goal)) + "%";
    });
  }
  function renderMoon() {
    var s = $("rj-moon"), off = Y().offset || 0, h = "";
    for (var o = -2; o <= 2; o++) h += '<option value="' + o + '"' + (o === off ? " selected" : "") + ">" + fmt(addDays(R.start, o), { weekday: "short", day: "numeric", month: "short", year: "numeric" }) + (o === 0 ? " (Umm al-Qura)" : "") + "</option>";
    s.innerHTML = h;
  }

  /* ---------- counting ---------- */
  function buzz(ms) { try { if (navigator.vibrate) navigator.vibrate(ms); } catch (e) {} }
  function bump(i, by) {
    var c = counts(sel), before = sum(c);
    c[i] = Math.max(0, Math.min(MAX[i], c[i] + by));
    setCounts(sel, c);
    if (by > 0) buzz(c[i] === MAX[i] ? [30, 60, 30] : 12);
    render();
    var card = cards[i];
    if (by > 0) { card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop"); }
    if (by > 0 && c[i] === MAX[i]) { track("rajab_item_done", { item: i, day: sel }); var nx = cards[i + 1]; if (nx && !nx.classList.contains("done") && window.innerWidth < 760) setTimeout(function () { nx.scrollIntoView({ behavior: "smooth", block: "center" }); }, 350); }
    if (before < DAILY && sum(c) >= DAILY) { track("rajab_day_done", { day: sel }); buzz([40, 80, 40, 80, 120]); }
  }
  document.addEventListener("click", function (e) {
    var t;
    if ((t = e.target.closest(".rj-tap"))) bump(cards.indexOf(t.closest(".rj-item")), 1);
    else if ((t = e.target.closest(".rj-minus"))) bump(cards.indexOf(t.closest(".rj-item")), -1);
    else if ((t = e.target.closest(".rj-cell"))) { sel = +t.getAttribute("data-day"); render(); $("rj-panel").scrollIntoView({ behavior: "smooth", block: "start" }); }
    else if (e.target.closest("#rj-prev")) { if (sel > 1) { sel--; render(); } }
    else if (e.target.closest("#rj-next")) { if (sel < 30) { sel++; render(); } }
    else if (e.target.closest("#rj-today")) { sel = Math.min(30, Math.max(1, todayN)); render(); }
    else if (e.target.closest("#rj-reset")) {
      if (!sum(counts(sel))) return;
      if (confirm("Reset all counts for day " + sel + " of Rajab? This cannot be undone.")) { setCounts(sel, [0, 0, 0, 0, 0, 0]); render(); track("rajab_reset"); }
    } else if (e.target.closest("#rj-share")) share();
    else if (e.target.closest("#rj-wake")) wake();
  });
  $("rj-moon").addEventListener("change", function () {
    Y().offset = parseInt(this.value, 10) || 0; Y().ot = Date.now(); persist(); queue();
    todayN = rajabDayOf(today); sel = Math.min(30, Math.max(1, todayN)); render(); track("rajab_moon", { offset: Y().offset });
  });
  document.addEventListener("keydown", function (e) {
    if (e.target.closest && e.target.closest("input, select, textarea")) return;
    if (e.key === "ArrowLeft" && sel > 1) { sel--; render(); }
    else if (e.key === "ArrowRight" && sel < 30) { sel++; render(); }
  });

  function share() {
    var data = { title: document.title, text: "A daily Rajab dhikr tracker that saves your progress.", url: location.origin + "/rajab" };
    if (navigator.share) navigator.share(data).catch(function () {});
    else if (navigator.clipboard) navigator.clipboard.writeText(data.url).then(function () { $("rj-share").textContent = "Link copied"; setTimeout(function () { $("rj-share").textContent = "Share this guide"; }, 2000); });
    track("rajab_share");
  }
  var lock = null;
  function wake() {
    var b = $("rj-wake");
    if (lock) { lock.release(); lock = null; b.setAttribute("aria-pressed", "false"); return; }
    if (!("wakeLock" in navigator)) { b.textContent = "Not supported on this browser"; return; }
    navigator.wakeLock.request("screen").then(function (l) {
      lock = l; b.setAttribute("aria-pressed", "true");
      l.addEventListener("release", function () { if (lock === l) { lock = null; b.setAttribute("aria-pressed", "false"); } });
    }).catch(function () {});
  }
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState !== "visible") return;
    var t = midnight(new Date());
    if (t - today !== 0) { var was = sel === todayN; today = t; todayN = rajabDayOf(today); if (was) sel = Math.min(30, Math.max(1, todayN)); render(); }
    if (lock === null && $("rj-wake").getAttribute("aria-pressed") === "true") wake();
  });

  /* ---------- optional cloud sync ---------- */
  var cloud = { user: null, clientId: null, checked: false, gsi: false, ready: false, dirty: false, timer: null };
  function api(path, opts) {
    opts = opts || {}; opts.credentials = "same-origin";
    opts.headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    return fetch(API + path, opts).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j._status = r.status; return j; }); });
  }
  function merge(a, b) { // newest edit of each day wins; same rule as the server
    var out = { years: {} };
    Object.keys(a.years || {}).concat(Object.keys(b.years || {})).forEach(function (yr) {
      if (out.years[yr]) return;
      var x = (a.years || {})[yr] || blankYear(), y = (b.years || {})[yr] || blankYear(), days = {};
      Object.keys(x.days || {}).forEach(function (d) { days[d] = x.days[d]; });
      Object.keys(y.days || {}).forEach(function (d) { if (!days[d] || y.days[d].t >= days[d].t) days[d] = y.days[d]; });
      var yn = (y.ot || 0) >= (x.ot || 0);
      out.years[yr] = { offset: yn ? (y.offset || 0) : (x.offset || 0), ot: Math.max(x.ot || 0, y.ot || 0), days: days };
    });
    return out;
  }
  function queue() { if (!cloud.user) return; cloud.dirty = true; clearTimeout(cloud.timer); status("Saving...", ""); cloud.timer = setTimeout(push, 1200); }
  function push(keepalive) {
    if (!cloud.user || !cloud.dirty) return;
    cloud.dirty = false;
    return api("rajab", { method: "PUT", body: JSON.stringify({ progress: mem }), keepalive: !!keepalive }).then(function (j) {
      if (j.ok) status("Saved to your account and this device", "ok");
      else if (j._status === 401) { cloud.dirty = true; signedOut(); status("Signed out. Counts are saved on this device; sign in again to sync.", "warn"); }
      else { cloud.dirty = true; status("Saved on this device. Syncing again shortly...", "warn"); cloud.timer = setTimeout(push, 8000); }
    }).catch(function () { cloud.dirty = true; status("Offline. Saved on this device; it will sync when you reconnect.", "warn"); cloud.timer = setTimeout(push, 15000); });
  }
  function adopt(user, server) {
    cloud.user = user;
    mem = merge(server || { years: {} }, mem);
    if (!mem.years[YR]) mem.years[YR] = blankYear();
    persist(); renderAccount(); render();
    cloud.dirty = true; push();
  }
  function signedOut() { cloud.user = null; renderAccount(); }
  function renderAccount() {
    var a = $("rj-acct"), g = $("rj-guest");
    a.hidden = !cloud.user; g.hidden = !!cloud.user;
    if (cloud.user) {
      $("rj-uname").textContent = cloud.user.name || "Signed in";
      $("rj-uemail").textContent = cloud.user.email || "";
      var av = $("rj-avatar"); if (cloud.user.picture) { av.src = cloud.user.picture; av.hidden = false; } else av.hidden = true;
    } else if (cloud.clientId) loadGsi();
    else if (cloud.checked) $("rj-gsi").innerHTML = '<span class="rj-muted">Sign-in is not available right now. Your counts are still saved on this device.</span>';
  }
  function drawButton() {
    if (!cloud.ready) return;
    var h = $("rj-gsi"); h.innerHTML = "";
    google.accounts.id.renderButton(h, { type: "standard", theme: root.getAttribute("data-theme") === "dark" ? "filled_black" : "outline", size: "large", text: "signin_with", shape: "pill", width: Math.max(200, Math.min(300, h.clientWidth || 260)) });
  }
  function loadGsi() {
    if (cloud.gsi) { drawButton(); return; }
    cloud.gsi = true;
    var s = document.createElement("script");
    s.src = "https://accounts.google.com/gsi/client"; s.async = true; s.defer = true;
    s.onload = function () {
      google.accounts.id.initialize({ client_id: cloud.clientId, callback: onCredential, auto_select: false, cancel_on_tap_outside: true, context: "signin", itp_support: true, use_fedcm_for_prompt: true });
      cloud.ready = true; drawButton();
    };
    s.onerror = function () { cloud.gsi = false; $("rj-gsi").innerHTML = '<span class="rj-muted">Google sign-in could not load. Your counts are still saved on this device.</span>'; };
    document.head.appendChild(s);
  }
  function onCredential(resp) {
    $("rj-gmsg").textContent = "Signing in...";
    api("login", { method: "POST", body: JSON.stringify({ credential: resp.credential }) }).then(function (j) {
      if (!j.ok) { $("rj-gmsg").textContent = j.error || "Sign-in did not work. Please try again."; return; }
      return api("rajab").then(function (r) { $("rj-gmsg").textContent = ""; adopt(j.user, r.ok ? r.progress : null); track("rajab_login"); });
    }).catch(function () { $("rj-gmsg").textContent = "Sign-in did not work. Check your connection and try again."; });
  }
  $("rj-signout").addEventListener("click", function () {
    push();
    api("logout", { method: "POST", body: "{}" }).finally(function () { try { google.accounts.id.disableAutoSelect(); } catch (x) {} signedOut(); savedNote(); track("rajab_logout"); });
  });
  $("rj-delete").addEventListener("click", function () {
    if (!confirm("Delete your Rajab counts from your account? The copy on this device stays until you reset it. Your IELTS and TEF data are not affected.")) return;
    api("rajab", { method: "DELETE" }).then(function (j) {
      if (!j.ok) { alert("Could not delete right now. Please try again."); return; }
      clearTimeout(cloud.timer); cloud.dirty = false; signedOutKeepSession(); status("Deleted from your account. Saved on this device only.", "ok"); track("rajab_delete");
    });
  });
  // After deleting cloud data, stop syncing this session so the device copy is not uploaded straight back.
  function signedOutKeepSession() { cloud.user = null; renderAccount(); }
  new MutationObserver(function () { if (!cloud.user && cloud.ready) drawButton(); }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("pagehide", function () { if (cloud.dirty && cloud.user) push(true); });
  window.addEventListener("storage", function (e) { if (e.key === KEY && e.newValue) { try { mem = JSON.parse(e.newValue); if (!mem.years[YR]) mem.years[YR] = blankYear(); render(); } catch (x) {} } });

  render(); renderAccount();
  root.classList.add("rj-ready");
  api("config").then(function (j) {
    cloud.clientId = j.clientId || null;
    return api("rajab");
  }).then(function (j) {
    cloud.checked = true;
    if (j && j.ok) adopt(j.user, j.progress); else renderAccount();
  }).catch(function () { cloud.checked = true; renderAccount(); });
  /* ---------- lecture videos: thumbnail first, YouTube player only after a tap (2026-12-15) ---------- */
  function playVideo(f) {
    if (!f || f.getAttribute("data-on")) return;
    var i = document.createElement("iframe");
    i.src = "https://www.youtube-nocookie.com/embed/" + f.getAttribute("data-id") + "?autoplay=1&rel=0&playsinline=1";
    i.title = f.getAttribute("data-title") || "Lecture video";
    i.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    i.allowFullscreen = true; i.loading = "lazy";
    i.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    i.style.cssText = "position:absolute;inset:0;width:100%;height:100%;border:0";
    f.innerHTML = ""; f.appendChild(i); f.setAttribute("data-on", "1"); f.removeAttribute("role"); f.removeAttribute("tabindex");
    try { if (window.shTrack) window.shTrack("lecture_play", { id: f.getAttribute("data-id"), page: location.pathname }); } catch (e) {}
  }
  document.addEventListener("click", function (e) { var f = e.target.closest && e.target.closest("#lectures .yt-frame"); if (f) playVideo(f); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var f = e.target.closest && e.target.closest("#lectures .yt-frame"); if (f) { e.preventDefault(); playVideo(f); }
  });
})();
