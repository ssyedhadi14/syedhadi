/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-15
 * Purpose: Shared daily amaal tracker for /shaban and /ramadhan (the Rajab page keeps its own rajab.js).
 *          Config comes from window.MT (written by build/sacred_months_page.py): Hijri month, item list with daily
 *          targets (1 = a tick box), and items that apply only on some days (days: [15]) or weekdays (weekday: 4).
 *          Progress is saved in this browser on every tap. Optional Google sign-in (the same session as /ielts,
 *          /tef and /rajab, functions/api/ielts/[[path]].js, routes "shaban" and "ramadhan") syncs it across
 *          devices; each day carries its last edit time and the newest edit of a day wins.
 *          The month's first day comes from the Umm al-Qura calendar in the browser (Intl), shifted by the reader's
 *          own moon sighting setting (-2 to +2 days). The month has 29 or 30 days, also from that calendar, so the day
 *          after a 29 day month (such as Eid al-Fitr after Ramadan) is never offered as a day 30. QA fixes 2026-12-15.
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var C = window.MT, app = document.getElementById("rj-app");
  if (!C || !app) return;
  var API = "/api/ielts/", KEY = "sc-" + C.slug + "-v1", DAY = 86400000;
  var MAX = C.items.map(function (it) { return it.target; }), N = MAX.length;
  var root = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };
  var cards = [].slice.call(app.querySelectorAll(".rj-item"));

  function track(n, p) { try { if (window.shTrack) window.shTrack(n, Object.assign({ page: C.slug }, p || {})); } catch (e) {} }
  function midnight(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return midnight(x); }
  function fmt(d, o) { return d.toLocaleDateString(undefined, o || { weekday: "short", day: "numeric", month: "short" }); }
  function zeros() { var a = []; for (var i = 0; i < N; i++) a.push(0); return a; }

  /* ---------- Hijri calendar ---------- */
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
  var FALLBACK = { year: C.fallbackYear, start: new Date(C.fallbackStart[0], C.fallbackStart[1] - 1, C.fallbackStart[2]) };
  function findMonth(today) {
    if (!hf) return FALLBACK;
    var h = hijri(today), back = h.month >= C.month ? -1 : 1, d = today;
    for (var i = 0; i < 400; i++) {
      var x = hijri(d);
      if (x.month === C.month && x.day === 1) return { year: x.year, start: midnight(d) };
      d = addDays(d, back);
    }
    return FALLBACK;
  }

  /* ---------- state ---------- */
  var today = midnight(new Date()), R = findMonth(today), YR = String(R.year);
  var LEN = 30;
  if (hf) { try { LEN = hijri(addDays(R.start, 29)).month === C.month ? 30 : 29; } catch (e) { LEN = 30; } }
  var mem = { years: {} }, canStore = true;
  function blankYear() { return { offset: 0, ot: 0, days: {} }; }
  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) { try { var j = JSON.parse(raw); if (j && j.years && typeof j.years === "object") mem = j; } catch (x) {} }
      localStorage.setItem(KEY + "-t", "1"); localStorage.removeItem(KEY + "-t");
    } catch (e) { canStore = false; }
    if (!mem.years[YR]) mem.years[YR] = blankYear();
  }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(mem)); canStore = true; } catch (e) { canStore = false; } }
  function Y() { var y = mem.years[YR]; if (!y || typeof y !== "object") y = mem.years[YR] = blankYear(); if (!y.days || typeof y.days !== "object") y.days = {}; return y; }
  function start() { return addDays(R.start, Y().offset || 0); }
  function dayOf(d) { return Math.round((midnight(d) - start()) / DAY) + 1; }
  function dateOf(n) { return addDays(start(), n - 1); }
  function counts(n) { var e = Y().days[n]; var c = e && Array.isArray(e.c) ? e.c.slice(0, N).map(function (v, i) { return Math.max(0, Math.min(MAX[i], v | 0)); }) : zeros(); while (c.length < N) c.push(0); return c; }
  function applies(i, n) {
    var it = C.items[i];
    if (it.days) return it.days.indexOf(n) >= 0;
    if (it.weekday !== undefined) return dateOf(n).getDay() === it.weekday;
    return true;
  }
  function score(n) { // share of the day's items done, each item weighted equally
    var c = counts(n), tot = 0, done = 0, full = 0;
    for (var i = 0; i < N; i++) if (applies(i, n)) { tot++; done += Math.min(1, c[i] / MAX[i]); if (c[i] >= MAX[i]) full++; }
    return { tot: tot, full: full, pct: tot ? Math.round(100 * done / tot) : 0 };
  }
  function setCounts(n, c) {
    var any = c.some(function (v) { return v > 0; });
    if (!any) delete Y().days[n]; else Y().days[n] = { c: c, t: Date.now() };
    persist(); queue();
  }

  load();
  var todayN = dayOf(today), sel = Math.min(LEN, Math.max(1, todayN));

  /* ---------- render ---------- */
  function status(t, cls) { var s = $("rj-sync"); if (s) { s.textContent = t; s.className = "rj-sync" + (cls ? " " + cls : ""); } }
  function savedNote() {
    if (cloud.user) return;
    if (canStore) status("Saved on this device", "ok");
    else status("Your browser is blocking storage, so progress will be lost on reload. Sign in to save it to your account.", "warn");
  }
  function render() {
    todayN = dayOf(today);
    var c = counts(sel), sc = score(sel), d = dateOf(sel);
    $("rj-day").textContent = "Day " + sel + " of " + C.monthName;
    $("rj-date").textContent = fmt(d, { weekday: "long", day: "numeric", month: "long" }) + " · " + YR + " AH";
    $("rj-today").hidden = sel === todayN || todayN < 1 || todayN > LEN;
    $("rj-prev").disabled = sel <= 1; $("rj-next").disabled = sel >= LEN;
    var tag = $("rj-tag");
    tag.textContent = sel === todayN ? "Today" : sel < todayN ? "Past day" : "Upcoming";
    tag.className = "rj-tag " + (sel === todayN ? "on" : "");
    $("rj-total").textContent = sc.full + " / " + sc.tot + " done";
    $("rj-pct").textContent = sc.pct + "%";
    $("rj-bar").style.width = sc.pct + "%";
    $("rj-prog").setAttribute("aria-valuenow", String(sc.pct));
    var special = [];
    cards.forEach(function (card) {
      var i = +card.getAttribute("data-i"), v = c[i], m = MAX[i], on = applies(i, sel);
      card.hidden = !on;
      if (!on) return;
      if (C.items[i].days || C.items[i].weekday !== undefined) special.push(C.items[i].tag || C.items[i].label);
      card.classList.toggle("done", v >= m);
      if (m > 1) {
        card.querySelector(".rj-n").textContent = v;
        card.querySelector(".rj-of").textContent = "/ " + m;
        card.querySelector(".rj-ring").style.setProperty("--p", (100 * v / m).toFixed(1));
        card.querySelector(".rj-tap").disabled = v >= m;
        card.querySelector(".rj-tap").setAttribute("aria-label", C.items[i].label + ": " + v + " of " + m + ". Tap to add one.");
        card.querySelector(".rj-minus").disabled = v <= 0;
      } else {
        var b = card.querySelector(".mt-check");
        b.setAttribute("aria-pressed", String(v >= 1));
        b.querySelector("span").textContent = v >= 1 ? "Done" : (C.items[i].doLabel || "Mark as done");
      }
    });
    var sp = $("mt-special");
    if (sp) {
      var uniq = special.filter(function (x, k) { return special.indexOf(x) === k; });
      sp.hidden = !uniq.length;
      if (uniq.length) sp.textContent = "Also today: " + uniq.join(" · ");
    }
    $("rj-done").hidden = sc.full < sc.tot;
    var pre = $("rj-pre");
    if (todayN < 1) { pre.hidden = false; pre.textContent = C.monthName + " " + YR + " begins on " + fmt(start(), { weekday: "long", day: "numeric", month: "long" }) + " (in " + (1 - todayN) + (1 - todayN === 1 ? " day" : " days") + "). You can look through the days now."; }
    else if (todayN > LEN) { pre.hidden = false; pre.textContent = C.monthName + " " + YR + " has ended. Your progress is kept below. May Allah accept it."; }
    else pre.hidden = true;
    renderMonth(); renderMoon(); savedNote();
  }
  function renderMonth() {
    var g = $("rj-grid"), h = "", full = 0;
    for (var n = 1; n <= LEN; n++) {
      var p = score(n).pct; if (p >= 100) full++;
      var mark = C.marks && C.marks[n] ? ' title="' + C.marks[n] + '"' : "";
      var cls = "rj-cell" + (n === sel ? " sel" : "") + (n === todayN ? " today" : "") + (p >= 100 ? " full" : p > 0 ? " part" : "") + (n > todayN ? " future" : "") + (C.marks && C.marks[n] ? " mt-mark" : "");
      h += '<button type="button" class="' + cls + '" data-day="' + n + '" style="--p:' + p + '"' + mark + ' aria-label="Day ' + n + ", " + fmt(dateOf(n), { day: "numeric", month: "short" }) + ", " + p + "% done" + (C.marks && C.marks[n] ? ", " + C.marks[n] : "") + '"' + (n === sel ? ' aria-current="date"' : "") + "><b>" + n + "</b><small>" + fmt(dateOf(n), { day: "numeric", month: "short" }) + "</small></button>";
    }
    g.innerHTML = h;
    $("rj-fulldays").textContent = full + (full === 1 ? " day" : " days") + " complete";
  }
  function renderMoon() {
    var s = $("rj-moon"), off = Y().offset || 0, h = "";
    for (var o = -2; o <= 2; o++) h += '<option value="' + o + '"' + (o === off ? " selected" : "") + ">" + fmt(addDays(R.start, o), { weekday: "short", day: "numeric", month: "short", year: "numeric" }) + (o === 0 ? " (Umm al-Qura)" : "") + "</option>";
    s.innerHTML = h;
  }

  /* ---------- counting ---------- */
  function buzz(ms) { try { if (navigator.vibrate) navigator.vibrate(ms); } catch (e) {} }
  function bump(i, by, set) {
    var c = counts(sel), before = score(sel).full;
    c[i] = set !== undefined ? set : Math.max(0, Math.min(MAX[i], c[i] + by));
    setCounts(sel, c);
    if (by > 0 || set === 1) buzz(c[i] === MAX[i] ? [30, 60, 30] : 12);
    render();
    var card = cards.filter(function (k) { return +k.getAttribute("data-i") === i; })[0];
    if (card && (by > 0 || set === 1)) { card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop"); }
    var sc = score(sel);
    if (c[i] === MAX[i]) track("mt_item_done", { item: C.items[i].id, day: sel });
    if (before < sc.tot && sc.full === sc.tot) { track("mt_day_done", { day: sel }); buzz([40, 80, 40, 80, 120]); }
  }
  document.addEventListener("click", function (e) {
    var t, card;
    if ((t = e.target.closest(".rj-tap")) && (card = t.closest(".rj-item"))) bump(+card.getAttribute("data-i"), 1);
    else if ((t = e.target.closest(".rj-minus")) && (card = t.closest(".rj-item"))) bump(+card.getAttribute("data-i"), -1);
    else if ((t = e.target.closest(".mt-check")) && (card = t.closest(".rj-item"))) { var i = +card.getAttribute("data-i"); bump(i, 0, counts(sel)[i] >= 1 ? 0 : 1); }
    else if ((t = e.target.closest(".rj-cell"))) { sel = +t.getAttribute("data-day"); render(); $("rj-panel").scrollIntoView({ behavior: "smooth", block: "start" }); }
    else if (e.target.closest("#rj-prev")) { if (sel > 1) { sel--; render(); } }
    else if (e.target.closest("#rj-next")) { if (sel < LEN) { sel++; render(); } }
    else if (e.target.closest("#rj-today")) { sel = Math.min(LEN, Math.max(1, todayN)); render(); }
    else if (e.target.closest("#rj-reset")) {
      if (!counts(sel).some(function (v) { return v > 0; })) return;
      if (confirm("Reset everything for day " + sel + " of " + C.monthName + "? This cannot be undone.")) { setCounts(sel, zeros()); render(); track("mt_reset"); }
    } else if (e.target.closest("#rj-share")) share();
    else if (e.target.closest("#rj-wake")) wake();
  });
  $("rj-moon").addEventListener("change", function () {
    Y().offset = parseInt(this.value, 10) || 0; Y().ot = Date.now(); persist(); queue();
    todayN = dayOf(today); sel = Math.min(LEN, Math.max(1, todayN)); render(); track("mt_moon", { offset: Y().offset });
  });
  document.addEventListener("keydown", function (e) {
    if (e.target.closest && e.target.closest("input, select, textarea, button")) return;
    if (e.key === "ArrowLeft" && sel > 1) { sel--; render(); }
    else if (e.key === "ArrowRight" && sel < LEN) { sel++; render(); }
  });
  function share() {
    var data = { title: document.title, text: "A daily " + C.monthName + " amaal tracker that saves your progress.", url: location.origin + "/" + C.slug };
    if (navigator.share) navigator.share(data).catch(function () {});
    else if (navigator.clipboard) navigator.clipboard.writeText(data.url).then(function () { $("rj-share").textContent = "Link copied"; setTimeout(function () { $("rj-share").textContent = "Share this guide"; }, 2000); });
    track("mt_share");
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
    if (t - today !== 0) { var was = sel === todayN; today = t; todayN = dayOf(today); if (was) sel = Math.min(LEN, Math.max(1, todayN)); render(); }
  });

  /* ---------- optional cloud sync ---------- */
  var cloud = { user: null, clientId: null, gsi: false, ready: false, dirty: false, timer: null, checked: false };
  function api(path, opts) {
    opts = opts || {}; opts.credentials = "same-origin";
    opts.headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    return fetch(API + path, opts).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j._status = r.status; return j; }); });
  }
  function merge(a, b) {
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
    return api(C.route, { method: "PUT", body: JSON.stringify({ progress: mem }), keepalive: !!keepalive }).then(function (j) {
      if (j.ok) status("Saved to your account and this device", "ok");
      else if (j._status === 401) { cloud.dirty = true; signedOut(); status("Signed out. Progress is saved on this device; sign in again to sync.", "warn"); }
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
    else if (cloud.checked) $("rj-gsi").innerHTML = '<span class="rj-muted">Sign-in is not available right now. Your progress is still saved on this device.</span>';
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
    s.onerror = function () { cloud.gsi = false; $("rj-gsi").innerHTML = '<span class="rj-muted">Google sign-in could not load. Your progress is still saved on this device.</span>'; };
    document.head.appendChild(s);
  }
  function onCredential(resp) {
    $("rj-gmsg").textContent = "Signing in...";
    api("login", { method: "POST", body: JSON.stringify({ credential: resp.credential }) }).then(function (j) {
      if (!j.ok) { $("rj-gmsg").textContent = j.error || "Sign-in did not work. Please try again."; return; }
      return api(C.route).then(function (r) { $("rj-gmsg").textContent = ""; adopt(j.user, r.ok ? r.progress : null); track("mt_login"); });
    }).catch(function () { $("rj-gmsg").textContent = "Sign-in did not work. Check your connection and try again."; });
  }
  $("rj-signout").addEventListener("click", function () {
    push();
    api("logout", { method: "POST", body: "{}" }).finally(function () { try { google.accounts.id.disableAutoSelect(); } catch (x) {} signedOut(); savedNote(); track("mt_logout"); });
  });
  $("rj-delete").addEventListener("click", function () {
    if (!confirm("Delete your " + C.monthName + " progress from your account? The copy on this device stays until you reset it. Your other trackers are not affected.")) return;
    api(C.route, { method: "DELETE" }).then(function (j) {
      if (!j.ok) { alert("Could not delete right now. Please try again."); return; }
      clearTimeout(cloud.timer); cloud.dirty = false; cloud.user = null; renderAccount(); status("Deleted from your account. Saved on this device only.", "ok"); track("mt_delete");
    });
  });
  new MutationObserver(function () { if (!cloud.user && cloud.ready) drawButton(); }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("pagehide", function () { if (cloud.dirty && cloud.user) push(true); });
  window.addEventListener("storage", function (e) { if (e.key === KEY && e.newValue) { try { mem = JSON.parse(e.newValue); if (!mem.years[YR]) mem.years[YR] = blankYear(); render(); } catch (x) {} } });

  render(); renderAccount();
  root.classList.add("rj-ready");
  api("config").then(function (j) {
    cloud.clientId = j.clientId || null;
    return api(C.route);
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
