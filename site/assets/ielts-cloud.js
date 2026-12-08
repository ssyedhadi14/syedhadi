/* syedcreates.com/ielts: Google sign-in (required) and account progress.
   Talks to functions/api/ielts/[[path]].js. Lessons and reading content are open to everyone; tests, drills,
   tracks and progress need a Google sign-in. The account is the source of truth: the browser keeps only a
   cache of the signed-in learner's progress, cleared on sign-out. Progress made in this browser before
   sign-in became required is merged into the account once, on first sign-in. */
(function () {
  "use strict";
  var API = "/api/ielts/";
  var st = { user: null, clientId: null, timer: null, dirty: false, gsi: false, gsiReady: false, checked: false, pending: null, listeners: [] };
  var $ = function (id) { return document.getElementById(id); };
  var root = document.documentElement;
  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function api(path, opts) {
    opts = opts || {};
    opts.credentials = "same-origin";
    if (!(opts.body instanceof Blob)) opts.headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    return fetch(API + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        j._status = r.status;
        return j;
      });
    });
  }

  function merge(a, b) {
    a = a || {}; b = b || {};
    var o = { lessons: {}, plan: {}, drills: {}, results: [], track: null, trackStart: {}, target: null };
    [a, b].forEach(function (x) {
      Object.keys(x.lessons || {}).forEach(function (k) { if (x.lessons[k]) o.lessons[k] = true; });
      Object.keys(x.plan || {}).forEach(function (k) { if (x.plan[k] && /^(fast|medium|slow):\d+:\d+$/.test(k)) o.plan[k] = true; });
      Object.keys(x.drills || {}).forEach(function (k) { o.drills[k] = Math.max(o.drills[k] || 0, +x.drills[k] || 0); });
      Object.keys(x.trackStart || {}).forEach(function (k) { var v = +x.trackStart[k]; if (v) o.trackStart[k] = o.trackStart[k] ? Math.min(o.trackStart[k], v) : v; });
    });
    var seen = {};
    (b.results || []).concat(a.results || []).forEach(function (r) {
      var k = r.skill + "|" + r.date; if (!seen[k]) { seen[k] = 1; o.results.push(r); }
    });
    o.results.sort(function (x, y) { return x.date - y.date; });
    o.track = b.track || a.track || null;
    o.target = b.target || a.target || null;
    return o;
  }

  function status(text, cls) {
    var s = $("ix-sync"); if (!s) return;
    s.textContent = text || ""; s.className = "ix-sync" + (cls ? " " + cls : "");
  }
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
      var av = $("ix-avatar");
      if (st.user.picture) { av.src = st.user.picture; av.hidden = false; } else av.hidden = true;
    } else if (st.checked) {
      if (st.clientId) loadGsi(); else noGsi("Sign-in is not available right now. Please try again later.");
    }
    st.listeners.forEach(function (f) { try { f(st.user); } catch (e) {} });
    try { document.dispatchEvent(new CustomEvent("ix-auth", { detail: st.user })); } catch (e) {}
  }
  function queue() {
    if (!st.user) return;
    st.dirty = true; clearTimeout(st.timer); status("Saving...");
    st.timer = setTimeout(push, 1000);
  }
  function push(keepalive) {
    if (!st.user || !st.dirty || !window.IX_APP) return;
    st.dirty = false;
    var body = JSON.stringify({ progress: window.IX_APP.load() });
    return api("progress", { method: "PUT", body: body, keepalive: !!keepalive }).then(function (j) {
      if (j.ok) status("Saved to your account", "ok");
      else if (j._status === 401) { st.dirty = true; status("Signed out. Sign in again to save.", "warn"); reauth(function () { push(); }); }
      else { st.dirty = true; status("Could not save. Retrying...", "warn"); st.timer = setTimeout(push, 8000); }
    }).catch(function () { st.dirty = true; status("Offline. Your progress will save when you reconnect.", "warn"); st.timer = setTimeout(push, 15000); });
  }
  function clearLocal() {
    if (window.IX_APP) window.IX_APP.setMem({ lessons: {}, plan: {}, results: [], drills: {}, track: null, trackStart: {}, target: null });
    try { localStorage.removeItem("ix_v1"); } catch (e) {}
  }
  function adopt(user, progress, firstLogin) {
    var local = window.IX_APP ? window.IX_APP.load() : {};
    // Merge the browser copy only if it belongs to nobody (pre sign-in progress) or to this same learner.
    var owner = null; try { owner = localStorage.getItem("ix_owner"); } catch (e) {}
    var useLocal = !owner || owner === user.sub;
    st.user = user;
    try { localStorage.setItem("ix_owner", user.sub); } catch (e) {}
    if (window.IX_APP) window.IX_APP.setMem(useLocal ? merge(local, progress || {}) : merge({}, progress || {}));
    st.checked = true;
    render();
    st.dirty = true; push();
    closeGate(); gateMsg("");
    if (st.pending) { var f = st.pending; st.pending = null; setTimeout(f, 60); }
  }
  function lost() {
    st.user = null; clearTimeout(st.timer); st.dirty = false; clearLocal(); status(""); render();
  }
  function onCredential(resp) {
    gateMsg("Signing in...");
    api("login", { method: "POST", body: JSON.stringify({ credential: resp.credential }) }).then(function (j) {
      if (j.ok) { adopt(j.user, j.progress, true); track("ielts_login"); }
      else gateMsg(j.error || "Sign-in did not work. Please try again.", true);
    }).catch(function () { gateMsg("Sign-in did not work. Check your connection and try again.", true); });
  }

  /* ---------- Google button(s) ---------- */
  function hosts() { return [].slice.call(document.querySelectorAll(".ix-gsi-host")); }
  function drawButton() {
    if (!st.gsiReady) return;
    var dark = root.getAttribute("data-theme") === "dark";
    hosts().forEach(function (h) {
      h.innerHTML = "";
      var w = Math.max(200, Math.min(320, (h.clientWidth || 300)));
      google.accounts.id.renderButton(h, { type: "standard", theme: dark ? "filled_black" : "outline", size: "large", text: "signin_with", shape: "pill", logo_alignment: "left", width: w });
    });
  }
  function noGsi(msg) {
    hosts().forEach(function (h) { h.innerHTML = '<span class="ix-muted">' + msg + "</span>"; });
  }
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

  /* ---------- sign-in prompt ---------- */
  var gate = null, lastFocus = null;
  function buildGate() {
    if (gate) return gate;
    gate = document.createElement("div");
    gate.className = "ix-gate"; gate.id = "ix-gate"; gate.hidden = true;
    gate.setAttribute("role", "dialog"); gate.setAttribute("aria-modal", "true"); gate.setAttribute("aria-labelledby", "ix-gate-h");
    gate.innerHTML = '<div class="ix-gate-card"><button type="button" class="ix-gate-x" aria-label="Close">&times;</button>' +
      '<span class="ix-tag">Free</span><h2 id="ix-gate-h">Sign in to continue</h2>' +
      '<p>Tests, drills and learning tracks need a quick Google sign-in, so every score and AI feedback report is saved to your account and you can track your progress on any device.</p>' +
      '<div class="ix-gsi-host"></div><p class="ix-gate-msg" aria-live="polite"></p>' +
      '<small>We keep your name, email, photo, scores, your writing and your speaking transcripts so you can review feedback later. Audio is never stored. <a href="/privacy#s-ielts">Privacy</a></small></div>';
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
    return gate;
  }
  // Sign-in can start from the prompt or from the dashboard button, so show messages in both places.
  function gateMsg(t, err) {
    [gate && gate.querySelector(".ix-gate-msg"), document.getElementById("ix-guest-msg")].forEach(function (m) {
      if (m) { m.textContent = t || ""; m.classList.toggle("err", !!err); }
    });
    status(err ? "" : t);
  }
  function openGate(fn) {
    st.pending = fn || null;
    buildGate(); gateMsg("");
    gate.querySelector("#ix-gate-h").textContent = "Sign in to continue";
    gate.querySelector("#ix-gate-h + p").textContent = "Tests, drills and learning tracks need a quick Google sign-in, so every score and AI feedback report is saved to your account and you can track your progress on any device.";
    lastFocus = document.activeElement;
    gate.hidden = false; root.classList.add("ix-gate-on");
    if (!st.clientId) noGsi("Sign-in is not available right now. Please try again later.");
    else { loadGsi(); drawButton(); try { google.accounts.id.prompt(); } catch (e) {} }
    setTimeout(function () { var x = gate.querySelector(".ix-gate-x"); if (x) x.focus(); }, 30);
    track("ielts_gate");
  }
  function closeGate() {
    if (!gate || gate.hidden) return;
    gate.hidden = true; root.classList.remove("ix-gate-on");
    if (lastFocus && lastFocus.focus) try { lastFocus.focus(); } catch (e) {}
  }
  // The session ended while the learner was working: ask them to sign in again without closing anything,
  // then carry on with what they were doing. Nothing on screen or in the browser copy is lost.
  function reauth(fn) {
    if (gate && !gate.hidden) { if (fn) st.pending = fn; return; }
    openGate(fn);
    var h = gate.querySelector("#ix-gate-h"), p = gate.querySelector("#ix-gate-h + p");
    if (h) h.textContent = "Please sign in again";
    if (p) p.textContent = "Your session has ended. Sign in again with Google and we will carry on from where you were. Nothing you have done is lost.";
  }
  // Run fn now if signed in, otherwise ask for sign-in and run it right after.
  function require(fn) {
    if (st.user) { fn(); return true; }
    if (!st.checked) { st.pending = fn; return false; }
    openGate(fn); return false;
  }

  function signOut() {
    push();
    api("logout", { method: "POST", body: "{}" }).finally(function () {
      try { google.accounts.id.disableAutoSelect(); } catch (e) {}
      try { localStorage.removeItem("ix_owner"); } catch (e) {}
      lost(); track("ielts_logout");
    });
  }
  function deleteData() {
    if (!confirm("Delete your IELTS scores, AI feedback reports and progress from your account and this browser? This cannot be undone.")) return;
    api("account", { method: "DELETE" }).then(function (j) {
      if (!j.ok && j._status !== 401) { alert("Could not delete right now. Please try again."); return; }
      try { localStorage.removeItem("ix_owner"); } catch (e) {}
      lost(); track("ielts_delete");
    });
  }

  window.IX_CLOUD = {
    queue: queue, merge: merge, api: api, require: require, reauth: reauth,
    signedIn: function () { return !!st.user; },
    user: function () { return st.user; },
    onAuth: function (f) { st.listeners.push(f); }
  };
  document.addEventListener("click", function (e) {
    if (e.target.closest("#ix-signout")) signOut();
    else if (e.target.closest("#ix-delete")) deleteData();
  });
  new MutationObserver(function () { if (!st.user && st.gsiReady) drawButton(); }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("pagehide", function () { if (st.dirty && st.user) push(true); });

  render();
  api("config").then(function (j) {
    st.clientId = j.clientId || null;
    return api("me");
  }).then(function (j) {
    if (j && j.ok) adopt(j.user, j.progress);
    else {
      st.checked = true;
      // A cached copy that belongs to an account is never shown to a signed-out visitor.
      var owner = null; try { owner = localStorage.getItem("ix_owner"); } catch (e) {}
      if (owner) clearLocal();
      render();
      if (st.pending) { var f = st.pending; st.pending = null; openGate(f); }
    }
  }).catch(function () { st.checked = true; render(); });
})();
