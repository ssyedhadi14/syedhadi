/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-09
 * Purpose: /tef Google sign-in and progress tracking. Uses the same sign-in and session as /ielts
 *          (functions/api/ielts/[[path]].js); TEF progress is stored separately under GET/PUT/DELETE /api/ielts/tef.
 *          Tracks saved scores (out of 699), study plan and module action plan ticks, watched videos,
 *          downloaded cheat sheets and the test date. Content stays open to everyone; only saving needs sign-in.
 *          Nothing is kept in the browser after sign-out.
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var API = "/api/ielts/";
  var MODS = [["co", "Listening"], ["ce", "Reading"], ["ee", "Writing"], ["eo", "Speaking"]];
  var root = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };
  var st = { user: null, checked: false, clientId: null, gsi: false, gsiReady: false, pending: null, dirty: false, timer: null, p: blank() };
  function blank() { return { scores: [], plan: {}, videos: {}, sheets: {}, testDate: null }; }
  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function api(path, opts) {
    opts = opts || {}; opts.credentials = "same-origin";
    opts.headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    return fetch(API + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { j._status = r.status; return j; });
    });
  }

  /* ---------- NCLC levels (same table the checker uses) ---------- */
  var table = null;
  try { table = JSON.parse(document.querySelector(".tf-check").getAttribute("data-tf-table")); } catch (e) {}
  var COL = { co: 1, ce: 2, ee: 3, eo: 4 };
  function level(id, v) {
    if (!table || v == null) return null;
    for (var i = 0; i < table.nclc.length; i++) if (v >= table.nclc[i][COL[id]]) return table.nclc[i][0];
    return 3; // below NCLC 4
  }
  var lvlText = function (n) { return n == null ? "-" : n < 4 ? "<4" : String(n); };

  /* ---------- save / load ---------- */
  function status(t, cls) { var s = $("ix-sync"); if (s) { s.textContent = t || ""; s.className = "ix-sync" + (cls ? " " + cls : ""); } }
  function queue() { if (!st.user) return; st.dirty = true; clearTimeout(st.timer); status("Saving..."); st.timer = setTimeout(push, 700); }
  function push(keepalive) {
    if (!st.user || !st.dirty) return;
    st.dirty = false;
    return api("tef", { method: "PUT", body: JSON.stringify({ progress: st.p }), keepalive: !!keepalive }).then(function (j) {
      if (j.ok) status("Saved to your account", "ok");
      else if (j._status === 401) { st.dirty = true; status("Signed out. Sign in again to save.", "warn"); openGate(push, true); }
      else { st.dirty = true; status("Could not save. Retrying...", "warn"); st.timer = setTimeout(push, 8000); }
    }).catch(function () { st.dirty = true; status("Offline. Your progress will save when you reconnect.", "warn"); st.timer = setTimeout(push, 15000); });
  }

  /* ---------- render ---------- */
  function render() {
    root.classList.toggle("ixs-checking", !st.checked);
    root.classList.toggle("ixs-guest", st.checked && !st.user);
    root.classList.toggle("ixs-auth", !!st.user);
    var acc = $("ix-account"), dash = $("ix-dash"), guest = $("ix-guest");
    if (acc) acc.hidden = !st.user;
    if (dash) dash.hidden = !st.user;
    if (guest) guest.hidden = !!st.user;
    if (st.user) {
      $("ix-uname").textContent = st.user.name || "Signed in";
      $("ix-uemail").textContent = st.user.email || "";
      var av = $("ix-avatar"); if (st.user.picture) { av.src = st.user.picture; av.hidden = false; } else av.hidden = true;
      $("tf-date").value = st.p.testDate || "";
      renderDash();
    } else if (st.checked) {
      if (st.clientId) loadGsi(); else noGsi("Sign-in is not available right now. Please try again later.");
    }
    renderTicks();
    saveBtn();
  }
  function renderTicks() {
    [].forEach.call(document.querySelectorAll(".tf-tick"), function (b) {
      var on = !!(st.user && st.p.plan[b.getAttribute("data-tick")]);
      b.setAttribute("aria-pressed", on ? "true" : "false");
      b.lastChild.textContent = on ? "Done" : "Mark done";
    });
    [].forEach.call(document.querySelectorAll(".ix-yt[data-yt]"), function (b) {
      b.classList.toggle("tf-seen", !!(st.user && st.p.videos[b.getAttribute("data-yt")]));
    });
  }
  function meter(id, n, of) { $("tf-m-" + id).textContent = n + " / " + of; $("tf-b-" + id).style.width = Math.round(100 * n / of) + "%"; }
  function renderDash() {
    var p = st.p, latest = {}, best = {};
    p.scores.forEach(function (r) { MODS.forEach(function (m) { var v = r[m[0]]; if (v == null) return; latest[m[0]] = v; best[m[0]] = Math.max(best[m[0]] || 0, v); }); });
    var lows = [], below = [];
    MODS.forEach(function (m) {
      var card = document.querySelector('.tf-skill[data-skill="' + m[0] + '"]'), v = latest[m[0]];
      if (v == null) { card.querySelector("b").textContent = "-"; card.querySelector("small").textContent = "No score yet"; card.className = "tf-skill"; return; }
      var n = level(m[0], v), gap = table.target[m[0]] - v;
      lows.push(n); if (n < 7) below.push(m[1]);
      card.querySelector("b").textContent = "NCLC " + lvlText(n);
      card.querySelector("small").textContent = v + " / 699" + (gap > 0 ? ", " + gap + " to NCLC 7" : ", target met") + (best[m[0]] > v ? " (best " + best[m[0]] + ")" : "");
      card.className = "tf-skill " + (n >= 7 ? "tf-skill-ok" : "tf-skill-gap");
    });
    var low = lows.length ? Math.min.apply(null, lows) : null;
    $("tf-low").textContent = low == null ? "-" : lvlText(low);
    $("tf-low-note").textContent = !lows.length ? "Save a score to see where you stand" :
      below.length ? "Below NCLC 7: " + below.join(", ") : lows.length < 4 ? "NCLC 7+ so far. Add the other modules." : "NCLC 7+ in all four modules";
    var planN = 0, actN = 0;
    Object.keys(p.plan).forEach(function (k) { if (/^w:/.test(k)) planN++; else actN++; });
    meter("plan", Math.min(planN, 5), 5); meter("act", Math.min(actN, 16), 16);
    meter("vid", Math.min(Object.keys(p.videos).length, 16), 16); meter("pdf", Object.keys(p.sheets).length, 4);
    var c = $("tf-count");
    if (p.testDate) {
      var d = Math.ceil((new Date(p.testDate + "T00:00:00") - new Date(new Date().toDateString())) / 86400000);
      c.textContent = d > 1 ? d + " days to your test" : d === 1 ? "Your test is tomorrow. Sleep well." : d === 0 ? "Test day. Bonne chance !" : "Test date has passed. Save your real scores in the checker.";
    } else c.textContent = "Add your test date above to see a countdown.";
    renderHistory(); renderChart();
  }
  function renderHistory() {
    var ol = $("tf-history"), s = st.p.scores.slice().reverse();
    if (!s.length) { ol.innerHTML = '<li class="ix-empty">No scores saved yet. Use the score checker below and press Save.</li>'; return; }
    ol.innerHTML = s.map(function (r) {
      var i = st.p.scores.indexOf(r);
      var cells = MODS.map(function (m) { var v = r[m[0]]; return '<span class="tf-h-' + (v == null ? "na" : level(m[0], v) >= 7 ? "ok" : "gap") + '" title="' + m[1] + '">' + m[0].toUpperCase() + " " + (v == null ? "-" : v) + "</span>"; }).join("");
      return '<li><div class="tf-h-row"><b>' + (r.kind === "real" ? "Real test" : "Mock test") + '</b><time>' + new Date(r.date).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" }) + '</time></div><div class="tf-h-cells">' + cells +
        '</div><button type="button" class="ix-link-btn tf-h-del" data-del="' + i + '" aria-label="Remove this saved score">Remove</button></li>';
    }).join("");
  }
  function renderChart() {
    var el = $("ix-chart"), lg = $("ix-legend"), res = st.p.scores;
    if (res.length < 2) { el.innerHTML = '<p class="ix-muted ix-chart-empty">Your NCLC level for each module will be plotted here after two or more saved scores.</p>'; lg.innerHTML = ""; return; }
    var W = Math.max(300, Math.round(el.clientWidth || 640)), H = W < 500 ? 200 : 240, L = 34, R = 12, T = 14, B = 26, lo = 3, hi = 10;
    var x = function (i) { return L + i * (W - L - R) / (res.length - 1); };
    var y = function (b) { return T + (hi - b) * (H - T - B) / (hi - lo); };
    var g = "";
    for (var b = lo; b <= hi; b++) g += '<line class="ix-grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(b) + '" y2="' + y(b) + '"/><text class="ix-ax" x="' + (L - 8) + '" y="' + (y(b) + 4) + '" text-anchor="end">' + (b === 3 ? "<4" : b) + "</text>";
    g += '<line class="ix-target-line" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(7) + '" y2="' + y(7) + '"/><text class="ix-ax ix-target-t" x="' + (W - R) + '" y="' + (y(7) - 5) + '" text-anchor="end">Target NCLC 7</text>';
    var f = function (d) { return new Date(d).toLocaleDateString(undefined, { day: "numeric", month: "short" }); };
    g += '<text class="ix-ax" x="' + L + '" y="' + (H - 6) + '">' + f(res[0].date) + '</text><text class="ix-ax" x="' + (W - R) + '" y="' + (H - 6) + '" text-anchor="end">' + f(res[res.length - 1].date) + "</text>";
    var used = [];
    MODS.forEach(function (m, si) {
      var pts = [];
      var dx = (si - 1.5) * 3; // small offset so modules at the same level stay visible
      res.forEach(function (r, i) { if (r[m[0]] != null) pts.push([x(i) + dx, y(level(m[0], r[m[0]])), r]); });
      if (!pts.length) return; used.push(si);
      if (pts.length > 1) g += '<polyline class="ix-line s' + si + '" points="' + pts.map(function (q) { return q[0] + "," + q[1]; }).join(" ") + '"/>';
      pts.forEach(function (q) {
        var lab = m[1] + ": " + q[2][m[0]] + " / 699, NCLC " + lvlText(level(m[0], q[2][m[0]])) + ", " + new Date(q[2].date).toLocaleDateString();
        g += '<g class="ix-pt" tabindex="0" aria-label="' + esc(lab) + '" data-tip="' + esc(lab) + '"><circle class="ix-hit" cx="' + q[0] + '" cy="' + q[1] + '" r="12"/><circle class="ix-dot s' + si + '" cx="' + q[0] + '" cy="' + q[1] + '" r="4.5"/></g>';
      });
    });
    el.innerHTML = '<svg width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="NCLC level over time for each module; the full list is in Saved scores">' + g + '</svg><div class="ix-tip" hidden></div>';
    lg.innerHTML = used.map(function (si) { return '<span><i class="s' + si + '"></i>' + MODS[si][1] + "</span>"; }).join("");
    var show = function (pt) {
      var tip = el.querySelector(".ix-tip"), svg = el.querySelector("svg"); if (!tip || !svg) return;
      if (!pt) { tip.hidden = true; return; }
      var c = pt.querySelector(".ix-dot"), r = svg.getBoundingClientRect(), sc = r.width / W;
      tip.textContent = pt.getAttribute("data-tip"); tip.hidden = false;
      tip.style.left = Math.min(Math.max(+c.getAttribute("cx") * sc, 110), r.width - 110) + "px"; tip.style.top = +c.getAttribute("cy") * sc + "px";
    };
    el.onmouseover = function (e) { show(e.target.closest(".ix-pt")); };
    el.onmouseleave = function () { show(null); };
    el.onfocusin = function (e) { show(e.target.closest(".ix-pt")); };
    el.onfocusout = function () { show(null); };
  }
  var cw = 0;
  window.addEventListener("resize", function () { var el = $("ix-chart"); if (!st.user || !el || Math.abs(el.clientWidth - cw) < 30) return; cw = el.clientWidth; renderChart(); });

  /* ---------- score checker: save ---------- */
  function readScores() {
    var o = {}, n = 0, bad = false;
    MODS.forEach(function (m) {
      var inp = document.querySelector('input[data-tf="' + m[0] + '"]'), raw = inp ? inp.value.trim() : "";
      if (raw === "") { o[m[0]] = null; return; }
      var v = Number(raw);
      if (!isFinite(v) || v < 0 || v > 699 || Math.floor(v) !== v) { bad = true; o[m[0]] = null; return; }
      o[m[0]] = v; n++;
    });
    return n && !bad ? o : null;
  }
  function saveMsg(t) { var m = $("tf-save-msg"); if (m) m.textContent = t || ""; }
  function saveBtn() {
    var b = $("tf-save"); if (!b) return;
    b.disabled = !readScores();
    b.textContent = st.user ? "Save to my progress" : "Sign in and save";
  }
  function saveScores() {
    var sc = readScores(); if (!sc) return;
    if (!st.user) { openGate(saveScores); return; }
    sc.date = Date.now(); sc.kind = $("tf-kind").value === "real" ? "real" : "mock";
    st.p.scores.push(sc); if (st.p.scores.length > 200) st.p.scores.shift();
    queue(); renderDash();
    saveMsg("Saved. See it in My progress at the top of the page.");
    track("tef_save_scores", { kind: sc.kind });
  }

  /* ---------- Google sign-in ---------- */
  function hosts() { return [].slice.call(document.querySelectorAll(".ix-gsi-host")); }
  function drawButton() {
    if (!st.gsiReady) return;
    var dark = root.getAttribute("data-theme") === "dark";
    hosts().forEach(function (h) {
      h.innerHTML = "";
      google.accounts.id.renderButton(h, { type: "standard", theme: dark ? "filled_black" : "outline", size: "large", text: "signin_with", shape: "pill", logo_alignment: "left", width: Math.max(200, Math.min(320, h.clientWidth || 300)) });
    });
  }
  function noGsi(msg) { hosts().forEach(function (h) { h.innerHTML = '<span class="ix-muted">' + msg + "</span>"; }); }
  function loadGsi() {
    if (st.gsi) { drawButton(); return; }
    st.gsi = true;
    var s = document.createElement("script");
    s.src = "https://accounts.google.com/gsi/client"; s.async = true; s.defer = true;
    s.onload = function () {
      google.accounts.id.initialize({ client_id: st.clientId, callback: onCredential, auto_select: false, cancel_on_tap_outside: true, context: "signin", itp_support: true, use_fedcm_for_prompt: true });
      st.gsiReady = true; drawButton();
    };
    s.onerror = function () { st.gsi = false; noGsi("Google sign-in could not load. Check that your browser or an ad blocker is not blocking accounts.google.com, then reload."); };
    document.head.appendChild(s);
  }
  function gateMsg(t, err) {
    [gate && gate.querySelector(".ix-gate-msg"), $("ix-guest-msg")].forEach(function (m) { if (m) { m.textContent = t || ""; m.classList.toggle("err", !!err); } });
  }
  function onCredential(resp) {
    gateMsg("Signing in...");
    api("login", { method: "POST", body: JSON.stringify({ credential: resp.credential }) }).then(function (j) {
      if (!j.ok) { gateMsg(j.error || "Sign-in did not work. Please try again.", true); return; }
      return api("tef").then(function (t) { adopt(j.user, t.ok ? t.progress : blank()); track("tef_login"); });
    }).catch(function () { gateMsg("Sign-in did not work. Check your connection and try again.", true); });
  }
  function adopt(user, progress) {
    st.user = user; st.p = Object.assign(blank(), progress || {}); st.checked = true;
    gateMsg(""); closeGate(); render();
    if (st.pending) { var f = st.pending; st.pending = null; setTimeout(f, 60); }
  }
  function lost() { st.user = null; st.p = blank(); clearTimeout(st.timer); st.dirty = false; status(""); render(); }

  var gate = null, lastFocus = null;
  function openGate(fn, again) {
    st.pending = fn || null;
    if (!gate) {
      gate = document.createElement("div");
      gate.className = "ix-gate"; gate.hidden = true;
      gate.setAttribute("role", "dialog"); gate.setAttribute("aria-modal", "true"); gate.setAttribute("aria-labelledby", "tf-gate-h");
      gate.innerHTML = '<div class="ix-gate-card"><button type="button" class="ix-gate-x" aria-label="Close">&times;</button><span class="ix-tag">Free</span><h2 id="tf-gate-h"></h2><p></p>' +
        '<div class="ix-gsi-host"></div><p class="ix-gate-msg" aria-live="polite"></p><small>We keep your name, email, photo and your TEF scores and ticks, nothing else. <a href="/privacy#s-tef">Privacy</a></small></div>';
      document.body.appendChild(gate);
      gate.addEventListener("click", function (e) { if (e.target === gate || e.target.closest(".ix-gate-x")) { st.pending = null; closeGate(); } });
      gate.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { st.pending = null; closeGate(); }
        if (e.key === "Tab") {
          var f = [].slice.call(gate.querySelectorAll("button, a[href], iframe")).filter(function (x) { return x.offsetParent !== null; });
          if (!f.length) return;
          if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
          else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
        }
      });
    }
    gate.querySelector("h2").textContent = again ? "Please sign in again" : "Sign in to save your progress";
    gate.querySelector("h2 + p").textContent = again ? "Your session has ended. Sign in again with Google and your change will be saved." : "A quick Google sign-in saves your scores and ticks to your account, so you can track your progress towards NCLC 7 on any device.";
    gateMsg("");
    lastFocus = document.activeElement;
    gate.hidden = false; root.classList.add("ix-gate-on");
    if (!st.clientId) noGsi("Sign-in is not available right now. Please try again later.");
    else { loadGsi(); drawButton(); try { google.accounts.id.prompt(); } catch (e) {} }
    setTimeout(function () { var x = gate.querySelector(".ix-gate-x"); if (x) x.focus(); }, 30);
    track("tef_gate");
  }
  function closeGate() {
    if (!gate || gate.hidden) return;
    gate.hidden = true; root.classList.remove("ix-gate-on");
    if (lastFocus && lastFocus.focus) try { lastFocus.focus(); } catch (e) {}
  }

  /* ---------- events ---------- */
  document.addEventListener("click", function (e) {
    var t;
    if ((t = e.target.closest(".tf-tick"))) {
      var k = t.getAttribute("data-tick");
      var go = function () { if (st.p.plan[k]) delete st.p.plan[k]; else st.p.plan[k] = true; queue(); renderTicks(); renderDash(); };
      if (st.user) go(); else openGate(go);
    } else if ((t = e.target.closest("#tf-save"))) saveScores();
    else if ((t = e.target.closest(".tf-h-del"))) {
      var i = +t.getAttribute("data-del");
      if (st.p.scores[i] && confirm("Remove this saved score?")) { st.p.scores.splice(i, 1); queue(); renderDash(); }
    } else if ((t = e.target.closest(".ix-cheat")) && st.user) {
      var m = (t.getAttribute("href") || "").match(/tef-(co|ce|ee|eo)-cheat/); if (m && !st.p.sheets[m[1]]) { st.p.sheets[m[1]] = true; queue(); renderDash(); }
    } else if (e.target.closest("#ix-signout")) {
      push();
      api("logout", { method: "POST", body: "{}" }).finally(function () { try { google.accounts.id.disableAutoSelect(); } catch (x) {} lost(); track("tef_logout"); });
    } else if (e.target.closest("#ix-delete")) {
      if (!confirm("Delete your saved TEF scores, ticks and test date from your account? Your IELTS data is not affected. This cannot be undone.")) return;
      api("tef", { method: "DELETE" }).then(function (j) {
        if (!j.ok) { alert("Could not delete right now. Please try again."); return; }
        st.p = blank(); clearTimeout(st.timer); st.dirty = false; status("TEF data deleted", "ok"); render(); track("tef_delete");
      });
    }
  });
  // Videos: mark as watched when played (capture, before tef.js swaps the button for the player).
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".ix-yt[data-yt]"); if (!b || !st.user) return;
    var id = b.getAttribute("data-yt"); if (!st.p.videos[id]) { st.p.videos[id] = true; queue(); renderDash(); }
  }, true);
  document.addEventListener("input", function (e) { if (e.target.matches && e.target.matches("input[data-tf]")) { saveBtn(); saveMsg(""); } });
  document.addEventListener("change", function (e) {
    if (e.target.id === "tf-date" && st.user) { var v = e.target.value; st.p.testDate = /^20\d\d-\d\d-\d\d$/.test(v) ? v : null; queue(); renderDash(); }
  });
  new MutationObserver(function () { if (!st.user && st.gsiReady) drawButton(); }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("pagehide", function () { if (st.dirty && st.user) push(true); });
  // Used by exam-paywall.js: run fn once signed in.
  window.TF_CLOUD = { require: function (fn) { if (st.user) fn(); else openGate(fn); }, signedIn: function () { return !!st.user; } };

  render();
  api("config").then(function (j) {
    st.clientId = j.clientId || null;
    return api("tef");
  }).then(function (j) {
    if (j && j.ok) adopt(j.user, j.progress);
    else { st.checked = true; render(); }
  }).catch(function () { st.checked = true; render(); });
})();
