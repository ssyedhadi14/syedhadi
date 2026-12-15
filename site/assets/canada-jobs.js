/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-15
 * Purpose: /canada-jobs. Profile tabs, role and city pickers that rewrite each board's search link, and an
 *          application tracker board (Saved, Applied, Interviewing, Offer, Closed) kept in localStorage on this
 *          device only, with CSV export. Data comes from window.CJ_DATA, written by build/canada_jobs_page.py.
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var D = window.CJ_DATA;
  if (!D) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function load(k, d) { try { var v = JSON.parse(localStorage.getItem(k) || "null"); return v === null ? d : v; } catch (e) { return d; } }
  function store(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }

  /* ---------- search ---------- */
  var pref = load("sc-canada-jobs-pref", { p: D.profiles[0].k, place: D.places[0].k, t: {} });
  function place() { return D.places.filter(function (x) { return x.k === pref.place; })[0] || D.places[0]; }
  function link(bk, q) {
    var b = D.boards[bk], pl = place();
    if (!b.url) return b.open;
    var loc = bk === "linkedin" ? pl.li : (bk === "jobbank" && pl.remote ? "" : pl.ix); // Job Bank has no remote location
    return b.url.replace("{q}", encodeURIComponent(q)).replace("{loc}", encodeURIComponent(loc)).replace("{remote}", pl.remote ? "&f_WT=2" : "");
  }
  function renderSearch() {
    $$(".cj-tab").forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.p === pref.p)); t.tabIndex = t.dataset.p === pref.p ? 0 : -1; });
    $$(".cj-panel").forEach(function (p) { p.hidden = p.dataset.p !== pref.p; });
    $$('input[name="cj-place"]').forEach(function (r) { r.checked = r.value === pref.place; });
    D.profiles.forEach(function (p) {
      var ti = Math.min(p.titles.length - 1, +(pref.t[p.k] || 0)), q = p.titles[ti][1], panel = $('.cj-panel[data-p="' + p.k + '"]');
      $$('input[name="cj-title-' + p.k + '"]', panel).forEach(function (r) { r.checked = +r.value === ti; });
      $$(".cj-board", panel).forEach(function (card) {
        var a = $(".cj-go", card), bk = card.dataset.b;
        a.href = link(bk, q);
        if (D.boards[bk].url) a.setAttribute("aria-label", "Search " + D.boards[bk].name + " for " + q + ", " + place().name + " (opens in a new tab)");
        else a.setAttribute("aria-label", "Open " + D.boards[bk].name + " (opens in a new tab)");
      });
    });
  }
  document.addEventListener("change", function (e) {
    var t = e.target;
    if (t.name === "cj-place") { pref.place = t.value; store("sc-canada-jobs-pref", pref); renderSearch(); track("cj_place", { v: t.value }); }
    else if (t.name && t.name.indexOf("cj-title-") === 0) { pref.t[t.name.slice(9)] = +t.value; store("sc-canada-jobs-pref", pref); renderSearch(); }
  });
  $$(".cj-tab").forEach(function (t, i, all) {
    t.addEventListener("click", function () { pref.p = t.dataset.p; store("sc-canada-jobs-pref", pref); renderSearch(); track("cj_profile", { v: pref.p }); });
    t.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      var n = all[(i + (e.key === "ArrowRight" ? 1 : all.length - 1)) % all.length]; n.click(); n.focus();
    });
  });
  document.addEventListener("click", function (e) {
    var a = e.target.closest(".cj-go");
    if (a) track("cj_search", { board: a.closest(".cj-board").dataset.b, profile: pref.p });
  });
  renderSearch();

  /* ---------- tracker ---------- */
  var KEY = "sc-canada-jobs-tracker-v1", COLS = ["saved", "applied", "interview", "offer", "closed"];
  var NAMES = { saved: "Saved", applied: "Applied", interview: "Interviewing", offer: "Offer", closed: "Closed" };
  var items = load(KEY, []), filter = false;
  if (!Array.isArray(items)) items = [];
  var kanban = $("#cj-kanban"), form = $("#cj-add");
  if (!kanban || !form) return;
  function save() { if (!store(KEY, items)) $("#cj-stats").textContent = "Your browser is blocking storage, so this board will clear when you leave."; }
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt !== undefined) n.textContent = txt; return n; }
  function safeLink(u) { try { var x = new URL(u); return /^https?:$/.test(x.protocol) ? x.href : ""; } catch (e) { return ""; } }
  function day(ts) { return new Date(ts).toLocaleDateString(undefined, { day: "numeric", month: "short" }); }
  function short(k) { var p = D.profiles.filter(function (x) { return x.k === k; })[0]; return p ? p.short : ""; }

  function render() {
    COLS.forEach(function (c) {
      var col = $('.cj-col[data-col="' + c + '"]', kanban), box = $(".cj-cards", col);
      var list = items.filter(function (it) { return it.col === c && (!filter || it.profile === pref.p); });
      $(".cj-n", col).textContent = list.length;
      box.innerHTML = "";
      if (!list.length) box.appendChild(el("p", "cj-empty", c === "saved" ? "Add a job above" : "Nothing here yet"));
      list.forEach(function (it) {
        var card = el("article", "cj-card"); card.dataset.id = it.id;
        var top = el("div", "cj-ctop");
        top.appendChild(el("b", "", it.role));
        top.appendChild(el("span", "cj-chip cj-chip-" + it.profile, short(it.profile)));
        card.appendChild(top);
        card.appendChild(el("span", "cj-co", it.company));
        var meta = el("small", "cj-meta", it.board + " · " + NAMES[it.col] + " " + day(it.moved || it.added));
        card.appendChild(meta);
        var acts = el("div", "cj-acts");
        var i = COLS.indexOf(it.col);
        var back = el("button", "cj-mv", "←"); back.type = "button"; back.dataset.act = "back"; back.disabled = i === 0; back.setAttribute("aria-label", "Move " + it.role + " back");
        var fwd = el("button", "cj-mv", "→"); fwd.type = "button"; fwd.dataset.act = "fwd"; fwd.disabled = i === COLS.length - 1; fwd.setAttribute("aria-label", "Move " + it.role + " to " + (NAMES[COLS[i + 1]] || ""));
        acts.appendChild(back); acts.appendChild(fwd);
        var u = safeLink(it.link);
        if (u) { var a = el("a", "cj-open", "Posting"); a.href = u; a.target = "_blank"; a.rel = "noopener noreferrer"; acts.appendChild(a); }
        var del = el("button", "cj-del", "Remove"); del.type = "button"; del.dataset.act = "del"; acts.appendChild(del);
        card.appendChild(acts);
        box.appendChild(card);
      });
    });
    var applied = items.filter(function (x) { return x.col !== "saved"; }).length;
    var talks = items.filter(function (x) { return x.col === "interview" || x.col === "offer"; }).length;
    var week = items.filter(function (x) { return x.col !== "saved" && x.appliedAt && Date.now() - x.appliedAt < 7 * 864e5; }).length;
    $("#cj-stats").textContent = items.length ? (applied + " applied · " + talks + " in interviews or offers · " + week + " applied in the last 7 days" + (applied ? " · " + Math.round(100 * talks / applied) + "% response" : "")) : "";
    $("#cj-filter").textContent = filter ? "Show both profiles" : "Show " + short(pref.p) + " only";
    $("#cj-filter").setAttribute("aria-pressed", String(filter));
  }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = new FormData(form), role = (f.get("role") || "").trim(), company = (f.get("company") || "").trim();
    if (!role || !company) return;
    items.unshift({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), role: role.slice(0, 120), company: company.slice(0, 120),
      board: f.get("board"), profile: f.get("profile"), link: safeLink((f.get("link") || "").trim()), col: "saved", added: Date.now() });
    save(); form.reset(); $('select[name="profile"]', form).value = pref.p; render(); $('input[name="role"]', form).focus(); track("cj_add");
  });
  kanban.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-act]"); if (!b) return;
    var id = b.closest(".cj-card").dataset.id, it = items.filter(function (x) { return x.id === id; })[0]; if (!it) return;
    var i = COLS.indexOf(it.col);
    if (b.dataset.act === "del") { if (!confirm("Remove " + it.role + " at " + it.company + "?")) return; items = items.filter(function (x) { return x.id !== id; }); }
    else {
      it.col = COLS[Math.max(0, Math.min(COLS.length - 1, i + (b.dataset.act === "fwd" ? 1 : -1)))]; it.moved = Date.now();
      if (it.col === "applied" && !it.appliedAt) it.appliedAt = Date.now();
      track("cj_move", { to: it.col });
    }
    save(); render();
  });
  $("#cj-filter").addEventListener("click", function () { filter = !filter; render(); });
  $("#cj-clear").addEventListener("click", function () {
    if (!items.length || !confirm("Remove all " + items.length + " jobs from this board? Export a CSV first if you want a copy.")) return;
    items = []; save(); render();
  });
  $("#cj-csv").addEventListener("click", function () {
    var rows = [["Role", "Company", "Profile", "Found on", "Stage", "Added", "Last moved", "Link"]];
    items.forEach(function (x) { rows.push([x.role, x.company, short(x.profile), x.board, NAMES[x.col], new Date(x.added).toISOString().slice(0, 10), x.moved ? new Date(x.moved).toISOString().slice(0, 10) : "", x.link || ""]); });
    var csv = rows.map(function (r) { return r.map(function (v) { v = String(v == null ? "" : v); if (/^[=+\-@]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; }).join(","); }).join("\r\n");
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob(["﻿" + csv], { type: "text/csv;charset=utf-8" })); a.download = "job-applications.csv";
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500); track("cj_csv");
  });
  document.addEventListener("click", function (e) { if (e.target.closest(".cj-tab")) { $('select[name="profile"]', form).value = pref.p; render(); } });
  window.addEventListener("storage", function (e) { if (e.key === KEY) { items = load(KEY, []); render(); } });
  $('select[name="profile"]', form).value = pref.p;
  render();
})();
