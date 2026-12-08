/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-09
 * Purpose: /tef page behaviour: module resource tabs, click-to-play YouTube, NCLC score checker,
 *          section tab highlight and back to top. No data leaves the browser.
 * Owner: Syed Hadi (syedcreates.com)
 */
/* ---------- resources: skill tabs + click-to-play YouTube ---------- */
(function () {
  var tabs = document.querySelectorAll(".ix-res-tabs [data-res]");
  function show(id) {
    tabs.forEach(function (t) { var on = t.getAttribute("data-res") === id; t.setAttribute("aria-selected", on ? "true" : "false"); t.tabIndex = on ? 0 : -1; });
    document.querySelectorAll(".ix-res-panel").forEach(function (p) { p.hidden = p.id !== "res-" + id; });
  }
  tabs.forEach(function (t, i) {
    t.tabIndex = i ? -1 : 0;
    t.addEventListener("click", function () { show(t.getAttribute("data-res")); });
    t.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      var n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      n.focus(); show(n.getAttribute("data-res"));
    });
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".ix-yt[data-yt]"); if (!b) return;
    var id = b.getAttribute("data-yt"); if (!/^[\w-]{11}$/.test(id)) return;
    var media = b.querySelector(".ix-yt-media"), f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
    f.title = b.querySelector(".ix-yt-t").textContent;
    f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";
    f.allowFullscreen = true;
    var wrap = document.createElement("div"); wrap.className = "ix-yt ix-yt-on";
    media.innerHTML = ""; media.appendChild(f);
    wrap.appendChild(media);
    Array.prototype.slice.call(b.children).forEach(function (c) { if (c !== media) wrap.appendChild(c); });
    b.replaceWith(wrap);
    if (typeof gtag === "function") try { gtag("event", "tef_video", { video: id }); } catch (x) {}
  });
})();

/* ---------- section tabs: highlight current section, back to top ---------- */
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll(".ix-tabs nav a[href^='#']"));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
  var nav = document.querySelector(".ix-tabs nav"), current = null;
  function mark() {
    var y = window.scrollY + 160, idx = -1;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top + window.scrollY <= y) idx = i; });
    if (idx === current) return; current = idx;
    links.forEach(function (a, i) { if (i === idx) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    var a = links[idx];
    if (a && nav && nav.scrollWidth > nav.clientWidth) {
      var l = a.offsetLeft - nav.clientWidth / 2 + a.clientWidth / 2;
      try { nav.scrollTo({ left: l, behavior: "smooth" }); } catch (e) { nav.scrollLeft = l; }
    }
  }
  var top = document.createElement("button");
  top.type = "button"; top.className = "ix-top"; top.setAttribute("aria-label", "Back to top");
  top.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); var h = document.querySelector("h1"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); } });
  document.body.appendChild(top);
  var ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { ticking = false; mark(); top.classList.toggle("on", window.scrollY > 1200); });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();
})();

/* ---------- NCLC score checker ---------- */
(function () {
  var box = document.querySelector(".tf-check"); if (!box) return;
  var data; try { data = JSON.parse(box.getAttribute("data-tf-table")); } catch (e) { return; }
  var COL = { co: 1, ce: 2, ee: 3, eo: 4 }, NAME = { co: "Listening", ce: "Reading", ee: "Writing", eo: "Speaking" };
  var inputs = Array.prototype.slice.call(box.querySelectorAll("input[data-tf]"));
  var sum = document.getElementById("tf-sum");
  function level(id, v) {
    for (var i = 0; i < data.nclc.length; i++) if (v >= data.nclc[i][COL[id]]) return data.nclc[i][0];
    return 0;
  }
  function update() {
    var done = 0, low = null, below = [];
    inputs.forEach(function (inp) {
      var id = inp.getAttribute("data-tf"), out = document.getElementById("tf-out-" + id), raw = inp.value.trim();
      out.className = "tf-out"; inp.removeAttribute("aria-invalid");
      if (raw === "") { out.textContent = ""; return; }
      var v = Number(raw);
      if (!isFinite(v) || v < 0 || v > 699 || Math.floor(v) !== v) { out.textContent = "Enter a whole number from 0 to 699"; out.className = "tf-out tf-bad"; inp.setAttribute("aria-invalid", "true"); return; }
      done++;
      var n = level(id, v), gap = data.target[id] - v;
      if (low === null || n < low) low = n;
      if (n >= 7) { out.innerHTML = "<b>NCLC " + n + "</b> Target met" + (n < 10 ? "" : ", top level"); out.className = "tf-out tf-ok"; }
      else { below.push(NAME[id]); out.innerHTML = "<b>" + (n ? "NCLC " + n : "Below NCLC 4") + "</b> " + gap + " points to NCLC 7"; out.className = "tf-out tf-gap"; }
    });
    if (!done) { sum.innerHTML = "<b>Enter at least one score</b><span>Your weakest module decides whether you get the French bonus.</span>"; sum.className = "tf-sum"; return; }
    if (below.length) {
      sum.className = "tf-sum tf-sum-gap";
      sum.innerHTML = "<b>Not yet: " + below.join(", ") + " below NCLC 7</b><span>Start with " + below[0].toLowerCase() + " in the Resources section. The French bonus needs NCLC 7 in all four modules.</span>";
    } else if (done < 4) {
      sum.className = "tf-sum tf-sum-ok";
      sum.innerHTML = "<b>NCLC 7 or higher so far</b><span>Add the other " + (4 - done) + " module" + (4 - done > 1 ? "s" : "") + " to check the full French bonus.</span>";
    } else {
      sum.className = "tf-sum tf-sum-ok";
      sum.innerHTML = "<b>NCLC " + low + " or higher in all four modules</b><span>That earns the 50 point French bonus in Express Entry if your English is CLB 5 or higher (25 points otherwise) and makes you eligible for French-language draws.</span>";
    }
    if (typeof gtag === "function" && done === 4) try { gtag("event", "tef_checker", { lowest: low }); } catch (x) {}
  }
  inputs.forEach(function (i) { i.addEventListener("input", update); });
})();

/* ---------- module cards open the matching resources tab ---------- */
document.addEventListener("click", function (e) {
  var a = e.target.closest("[data-res-open]"); if (!a) return;
  var t = document.querySelector('.ix-res-tabs [data-res="' + a.getAttribute("data-res-open") + '"]');
  if (t) t.click();
});
