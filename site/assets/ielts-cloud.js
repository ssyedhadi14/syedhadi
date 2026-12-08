/* syedcreates.com/ielts: Google sign-in and cloud progress sync.
   Talks to functions/api/ielts/[[path]].js. Signed out, everything still works from localStorage (ielts.js).
   Signed in, the browser copy and the account copy are merged once, then every change is saved to the account. */
(function () {
  "use strict";
  var API = "/api/ielts/";
  var st = { user: null, clientId: null, timer: null, dirty: false, gsi: false };
  var $ = function (id) { return document.getElementById(id); };
  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function api(path, opts) {
    opts = opts || {};
    opts.credentials = "same-origin";
    opts.headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    return fetch(API + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { j._status = r.status; return j; });
    });
  }

  function merge(a, b) {
    a = a || {}; b = b || {};
    var o = { lessons: {}, plan: {}, drills: {}, results: [], track: null, trackStart: {} };
    [a, b].forEach(function (x) {
      Object.keys(x.lessons || {}).forEach(function (k) { if (x.lessons[k]) o.lessons[k] = true; });
      Object.keys(x.plan || {}).forEach(function (k) { if (x.plan[k] && /^(fast|medium|slow):\d+:\d+$/.test(k)) o.plan[k] = true; });
      Object.keys(x.drills || {}).forEach(function (k) { o.drills[k] = Math.max(o.drills[k] || 0, +x.drills[k] || 0); });
      Object.keys(x.trackStart || {}).forEach(function (k) { var v = +x.trackStart[k]; if (v) o.trackStart[k] = o.trackStart[k] ? Math.min(o.trackStart[k], v) : v; });
    });
    var seen = {};
    (a.results || []).concat(b.results || []).forEach(function (r) {
      var k = r.skill + "|" + r.date; if (!seen[k]) { seen[k] = 1; o.results.push(r); }
    });
    o.results.sort(function (x, y) { return x.date - y.date; });
    o.track = b.track || a.track || null;
    return o;
  }

  function status(text, cls) {
    var s = $("ix-sync"); if (!s) return;
    s.textContent = text || ""; s.className = "ix-sync" + (cls ? " " + cls : "");
  }
  function render() {
    var box = $("ix-account"); if (!box) return;
    var out = box.querySelector(".ix-acc-out"), inn = box.querySelector(".ix-acc-in");
    if (st.user) {
      out.hidden = true; inn.hidden = false;
      $("ix-uname").textContent = st.user.name || "Signed in";
      $("ix-uemail").textContent = st.user.email || "";
      var av = $("ix-avatar");
      if (st.user.picture) { av.src = st.user.picture; av.hidden = false; } else av.hidden = true;
    } else {
      inn.hidden = true; out.hidden = false;
      var off = !st.clientId;
      box.classList.toggle("ix-acc-off", off);
      if (!off) loadGsi();
    }
  }
  function queue() {
    if (!st.user) return;
    st.dirty = true; clearTimeout(st.timer); status("Saving...");
    st.timer = setTimeout(push, 1200);
  }
  function push(keepalive) {
    if (!st.user || !st.dirty || !window.IX_APP) return;
    st.dirty = false;
    var body = JSON.stringify({ progress: window.IX_APP.load() });
    return api("progress", { method: "PUT", body: body, keepalive: !!keepalive }).then(function (j) {
      if (j.ok) status("Saved to your Google account", "ok");
      else if (j._status === 401) { st.user = null; render(); status(""); }
      else { st.dirty = true; status("Could not save. Retrying...", "warn"); st.timer = setTimeout(push, 8000); }
    }).catch(function () { st.dirty = true; status("Offline. Your progress will sync when you reconnect.", "warn"); st.timer = setTimeout(push, 15000); });
  }
  function adopt(user, progress) {
    st.user = user;
    if (window.IX_APP) window.IX_APP.setMem(merge(window.IX_APP.load(), progress || {}));
    render();
    st.dirty = true; push();
  }
  function onCredential(resp) {
    status("Signing in...");
    api("login", { method: "POST", body: JSON.stringify({ credential: resp.credential }) }).then(function (j) {
      if (j.ok) { adopt(j.user, j.progress); track("ielts_login"); }
      else alert(j.error || "Sign-in did not work. Please try again.");
    }).catch(function () { alert("Sign-in did not work. Check your connection and try again."); });
  }
  function drawButton() {
    var host = $("ix-gsi"); if (!host || !window.google || !google.accounts || !google.accounts.id) return;
    host.innerHTML = "";
    var dark = document.documentElement.getAttribute("data-theme") === "dark";
    google.accounts.id.renderButton(host, { type: "standard", theme: dark ? "filled_black" : "outline", size: "large", text: "signin_with", shape: "pill", logo_alignment: "left", width: 260 });
  }
  function loadGsi() {
    if (st.gsi) { drawButton(); return; }
    st.gsi = true;
    var s = document.createElement("script");
    s.src = "https://accounts.google.com/gsi/client"; s.async = true; s.defer = true;
    s.onload = function () {
      google.accounts.id.initialize({ client_id: st.clientId, callback: onCredential, auto_select: false, cancel_on_tap_outside: true, context: "signin", itp_support: true, use_fedcm_for_prompt: true });
      drawButton();
    };
    s.onerror = function () { st.gsi = false; var h = $("ix-gsi"); if (h) h.innerHTML = '<span class="ix-muted">Google sign-in could not load. Check that your browser is not blocking accounts.google.com.</span>'; };
    document.head.appendChild(s);
  }
  function signOut() {
    push();
    api("logout", { method: "POST", body: "{}" }).finally(function () {
      try { google.accounts.id.disableAutoSelect(); } catch (e) {}
      st.user = null; status(""); render(); track("ielts_logout");
    });
  }
  function deleteData() {
    if (!confirm("Delete your saved IELTS progress from your Google-linked account and from this browser? This cannot be undone.")) return;
    api("account", { method: "DELETE" }).then(function (j) {
      if (!j.ok && j._status !== 401) { alert("Could not delete right now. Please try again."); return; }
      st.user = null; clearTimeout(st.timer); st.dirty = false;
      if (window.IX_APP) window.IX_APP.setMem({ lessons: {}, plan: {}, results: [], drills: {}, track: null, trackStart: {} });
      render(); status(""); track("ielts_delete");
    });
  }

  window.IX_CLOUD = { queue: queue, merge: merge };
  document.addEventListener("click", function (e) {
    if (e.target.closest("#ix-signout")) signOut();
    else if (e.target.closest("#ix-delete")) deleteData();
  });
  new MutationObserver(function () { if (!st.user && st.clientId && st.gsi) drawButton(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("pagehide", function () { if (st.dirty && st.user) push(true); });

  api("config").then(function (j) {
    st.clientId = j.clientId || null;
    return api("me");
  }).then(function (j) {
    if (j && j.ok) adopt(j.user, j.progress); else render();
  }).catch(function () { render(); });
})();
