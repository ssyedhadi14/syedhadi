/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-11
 * Purpose: /shia-laws. Loads the official PDF only when the reader reaches the viewer, picks a viewer that works
 *          on the device (the browser's own PDF viewer on desktop, Google's viewer on phones, where browsers do
 *          not show PDFs inside a page), lets the reader switch, and filters the chapter map as they type.
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var frame = document.getElementById("sl-frame");
  if (frame) {
    var pdf = frame.getAttribute("data-pdf");
    var urls = { direct: pdf + "#view=FitH", google: "https://docs.google.com/viewer?embedded=true&url=" + encodeURIComponent(pdf) };
    var mobile = window.matchMedia("(max-width: 820px)").matches || /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    var mode = mobile ? "google" : "direct", loaded = false;
    var btns = document.querySelectorAll("[data-sl-view]");
    var wait = document.getElementById("sl-load");
    function set(m) {
      mode = m;
      [].forEach.call(btns, function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-sl-view") === m)); });
      if (loaded) { wait.hidden = false; frame.src = urls[m]; }
    }
    function load() {
      if (loaded) return;
      loaded = true; frame.src = urls[mode];
    }
    frame.addEventListener("load", function () { if (frame.src) wait.hidden = true; });
    [].forEach.call(btns, function (b) { b.addEventListener("click", function () { set(b.getAttribute("data-sl-view")); load(); }); });
    set(mode);
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { load(); io.disconnect(); } }, { rootMargin: "400px" });
      io.observe(frame);
    } else load();
    document.querySelectorAll('a[href="#read"]').forEach(function (a) { a.addEventListener("click", load); });
  }

  var q = document.getElementById("sl-q");
  if (q) {
    var cards = document.querySelectorAll(".sl-chap"), groups = document.querySelectorAll(".sl-group");
    var count = document.getElementById("sl-count"), none = document.getElementById("sl-none"), base = count.textContent;
    q.addEventListener("input", function () {
      var t = q.value.trim().toLowerCase(), shown = 0;
      [].forEach.call(cards, function (c) {
        var hit = !t || c.getAttribute("data-k").indexOf(t) > -1;
        c.hidden = !hit; if (hit) shown++;
      });
      [].forEach.call(groups, function (g) { g.hidden = !g.querySelector(".sl-chap:not([hidden])"); });
      count.textContent = t ? shown + (shown === 1 ? " match" : " matches") : base;
      none.style.display = shown ? "none" : "block";
    });
  }
})();
