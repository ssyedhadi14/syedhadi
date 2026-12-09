/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-09
 * Purpose: ₹99 one-time unlock for /ielts and /tef (original price ₹399), paid through Polar like /skill-pack.
 *          Shows the offer card under the hero, locks the paid sections until the signed-in Google account has
 *          paid, sends the learner to a Polar checkout created by /api/ielts/pay/checkout and confirms the
 *          payment on return. Does nothing while the paywall is off on the server (no Polar keys set).
 *          Config on the script tag: data-exam="ielts|tef", data-lock="section ids, comma separated".
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var me = document.currentScript;
  var EXAM = me.getAttribute("data-exam");
  var LOCK = (me.getAttribute("data-lock") || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean);
  var API = "/api/ielts/pay/";
  var root = document.documentElement;
  var COPY = {
    ielts: {
      title: "IELTS General Training full course",
      points: ["16 lessons, from format to test day", "Full mock test plus timed practice tests", "AI marking for Writing and Speaking", "5, 10 and 30 day learning tracks", "Cheat sheets and resources for all 4 skills"]
    },
    tef: {
      title: "TEF Canada full prep kit for NCLC 7+",
      points: ["Score checker with NCLC levels and gap to 7", "4 module guides with 4 week plans", "4 one page cheat sheet PDFs", "16 hand picked prep videos", "8 week study plan with progress ticks"]
    }
  }[EXAM];
  if (!COPY) return;
  var st = { info: null, paid: false, busy: false, checked: false };
  var card, bar;

  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function cloud() { return window.IX_CLOUD || window.TF_CLOUD || null; }
  function signedIn() { return root.classList.contains("ixs-auth"); }
  function call(path, opts) {
    opts = opts || {};
    opts.credentials = "same-origin";
    opts.headers = { "Content-Type": "application/json" };
    return fetch(API + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { j._status = r.status; return j; });
    });
  }
  function money(n) { return st.info.currency + n; }

  /* ---------- UI ---------- */
  function build() {
    var i = st.info, off = Math.round((1 - i.price / i.mrp) * 100);
    card = document.createElement("section");
    card.className = "pw-offer"; card.id = "unlock"; card.setAttribute("aria-label", "Unlock the full course");
    card.innerHTML =
      '<div class="wrap"><div class="pw-card">' +
        '<div class="pw-left"><span class="pw-ltd"><i></i>Limited time offer</span>' +
          '<h2>' + COPY.title + '</h2>' +
          '<ul class="pw-list">' + COPY.points.map(function (p) { return '<li>' + p + '</li>'; }).join("") + '</ul></div>' +
        '<div class="pw-right">' +
          '<div class="pw-price"><s aria-label="Original price ' + money(i.mrp) + '">' + money(i.mrp) + '</s><span class="pw-off">' + off + '% OFF</span></div>' +
          '<div class="pw-now"><b>' + money(i.price) + '</b><small>one time</small></div>' +
          '<p class="pw-sub">Pay once, keep access on your Google account.</p>' +
          '<button type="button" class="btn ix-btn-main pw-buy" data-pw-buy>Unlock full access for ' + money(i.price) + '</button>' +
          '<p class="pw-msg" aria-live="polite"></p>' +
          '<p class="pw-trust">Secure checkout by Polar &middot; Instant unlock &middot; <button type="button" class="pw-restore" data-pw-restore>Already paid? Restore access</button></p>' +
        '</div>' +
        '<div class="pw-done" hidden><span class="pw-tick" aria-hidden="true">&#10003;</span><div><b>Full access unlocked</b><small>Thank you. Every lesson, test and tool on this page is open on your account.</small></div></div>' +
      '</div></div>';
    var hero = document.querySelector("header.ix-hero");
    if (hero && hero.parentNode) hero.parentNode.insertBefore(card, hero.nextSibling);

    LOCK.forEach(function (id) {
      var s = document.getElementById(id); if (!s) return;
      s.classList.add("pw-gated");
      var veil = document.createElement("div");
      veil.className = "pw-veil";
      veil.innerHTML = '<div class="pw-veil-card"><span class="pw-lock" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></span>' +
        '<b>Part of the full course</b><small><s>' + money(st.info.mrp) + '</s> ' + money(st.info.price) + ' one time</small>' +
        '<button type="button" class="btn ix-btn-main" data-pw-buy>Unlock for ' + money(st.info.price) + '</button></div>';
      s.appendChild(veil);
    });

    bar = document.createElement("div");
    bar.className = "pw-bar"; bar.hidden = true;
    bar.innerHTML = '<span><b>Limited time:</b> <s>' + money(st.info.mrp) + '</s> <b class="pw-bar-p">' + money(st.info.price) + '</b> <span class="pw-bar-long">for the full ' + (EXAM === "tef" ? "TEF Canada kit" : "IELTS course") + '</span></span><button type="button" class="btn ix-btn-main" data-pw-buy>Unlock now</button>';
    document.body.appendChild(bar);
    // Show the bar only when no other unlock button is on screen, so it never doubles up or covers one.
    var seen = new Set();
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); });
        barState();
      });
      io.observe(card);
      [].forEach.call(document.querySelectorAll(".pw-veil-card"), function (v) { io.observe(v); });
    }
    window.addEventListener("scroll", barState, { passive: true });
    function barState() {
      var show = !st.paid && window.scrollY > 500 && seen.size === 0;
      bar.hidden = !show;
      root.classList.toggle("pw-bar-on", show);
    }
    st.barState = barState;
  }
  function msg(t, err) {
    var m = card && card.querySelector(".pw-msg"); if (!m) return;
    m.textContent = t || ""; m.classList.toggle("err", !!err);
  }
  function render() {
    root.classList.toggle("pw-locked", !st.paid);
    root.classList.toggle("pw-paid", st.paid);
    if (!card) return;
    card.querySelector(".pw-left").hidden = st.paid;
    card.querySelector(".pw-right").hidden = st.paid;
    card.querySelector(".pw-done").hidden = !st.paid;
    if (st.barState) st.barState();
    [].forEach.call(document.querySelectorAll("[data-pw-buy]"), function (b) { b.disabled = st.busy; });
    // Keep locked content out of keyboard and screen reader reach.
    LOCK.forEach(function (id) {
      var s = document.getElementById(id); if (!s) return;
      [].forEach.call(s.children, function (c) { if (!c.classList.contains("pw-veil")) { if (st.paid) c.removeAttribute("inert"); else c.setAttribute("inert", ""); } });
    });
  }

  /* ---------- payment ---------- */
  function refresh() {
    if (!signedIn()) { st.paid = false; render(); return Promise.resolve(); }
    return call("status?product=" + EXAM).then(function (j) { if (j.ok) { st.paid = !!j.paid; render(); } });
  }
  function checkout() {
    if (st.busy) return;
    st.busy = true; render(); msg("Opening secure checkout...");
    track("paywall_checkout", { exam: EXAM });
    call("checkout", { method: "POST", body: JSON.stringify({ product: EXAM }) }).then(function (j) {
      if (j.ok && j.paid) { st.paid = true; st.busy = false; msg(""); render(); return; }
      if (j.ok && j.url) { location.href = j.url; return; }
      st.busy = false; render();
      if (j._status === 401) { msg("Please sign in again, then tap unlock.", true); return; }
      msg(j.error || "Checkout could not start. Please try again.", true);
    }).catch(function () { st.busy = false; render(); msg("Checkout could not start. Check your connection and try again.", true); });
  }
  function verify(checkoutId, tries) {
    st.busy = true; render(); msg(checkoutId ? "Confirming your payment..." : "Checking for your purchase...");
    return call("verify", { method: "POST", body: JSON.stringify({ product: EXAM, checkoutId: checkoutId || null }) }).then(function (j) {
      if (j.ok && j.paid) {
        st.paid = true; st.busy = false; msg(""); render(); track("paywall_paid", { exam: EXAM });
        return;
      }
      // Polar can take a few seconds to mark a payment as succeeded.
      if (checkoutId && tries > 0) return new Promise(function (r) { setTimeout(r, 2500); }).then(function () { return verify(checkoutId, tries - 1); });
      st.busy = false; render();
      msg(checkoutId ? "We could not confirm the payment yet. If you were charged, tap Restore access in a minute or email ssyedhadi14@gmail.com." : "No purchase found on this Google account. Signed in with a different email at checkout? Email ssyedhadi14@gmail.com.", true);
    }).catch(function () { st.busy = false; render(); msg("Could not check right now. Please try again.", true); });
  }
  // The shared sign-in dialog says "Free"; when it opens from the paywall, say what happens next instead.
  function relabel() {
    var g = document.querySelector(".ix-gate"); if (!g || g.hidden) return;
    var tag = g.querySelector(".ix-tag"), h = g.querySelector("h2"), p = g.querySelector("h2 + p");
    if (!g._pw) g._pw = { tag: tag && tag.textContent, h: h && h.textContent, p: p && p.textContent };
    if (tag) tag.textContent = "Step 1 of 2";
    if (h) h.textContent = "Sign in, then unlock for " + money(st.info.price);
    if (p) p.textContent = "Your purchase is saved to your Google account, so you keep full access on any device.";
    var mo = new MutationObserver(function () {
      if (!g.hidden) return;
      mo.disconnect();
      if (g._pw) { if (tag) tag.textContent = g._pw.tag; if (h) h.textContent = g._pw.h; if (p) p.textContent = g._pw.p; g._pw = null; }
    });
    mo.observe(g, { attributes: true, attributeFilter: ["hidden"] });
  }
  function needSignIn(fn) {
    var c = cloud();
    if (c && c.require) { c.require(fn); setTimeout(relabel, 0); return; }
    var d = document.getElementById("dashboard"); if (d) d.scrollIntoView({ behavior: "smooth" });
    msg("Sign in with Google first, then tap unlock.", true);
  }

  document.addEventListener("click", function (e) {
    if (!st.info || !st.info.enabled) return;
    if (e.target.closest("[data-pw-buy]")) { e.preventDefault(); track("paywall_click", { exam: EXAM }); needSignIn(checkout); }
    else if (e.target.closest("[data-pw-restore]")) { e.preventDefault(); needSignIn(function () { verify(null, 0); }); }
  });

  function onAuthChange() {
    if (!st.info || !st.info.enabled) return;
    var url = new URL(location.href), cid = url.searchParams.get("checkout_id");
    if (signedIn() && cid) {
      url.searchParams.delete("checkout_id");
      history.replaceState(null, "", url.pathname + url.search + url.hash);
      verify(cid, 6);
    } else refresh();
  }

  fetch(API + "config", { credentials: "same-origin" }).then(function (r) { return r.json(); }).then(function (j) {
    st.info = j && j[EXAM];
    if (!st.info || !st.info.enabled) return;
    build(); render();
    var last = signedIn();
    onAuthChange();
    new MutationObserver(function () { var now = signedIn(); if (now !== last) { last = now; onAuthChange(); } }).observe(root, { attributes: true, attributeFilter: ["class"] });
  }).catch(function () {});
})();
