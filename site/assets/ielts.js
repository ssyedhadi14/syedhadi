/* syedcreates.com/ielts: free IELTS General Training portal engine.
   Content comes from ielts-data.js. Tests, drills and tracks need a Google sign-in (ielts-cloud.js); progress is
   saved to the learner's account, with localStorage ("ix_v1") as a cache. Writing and Speaking are marked by AI
   through /api/ielts/assess/*, Listening and Reading mistakes get AI insights, and the AI coach reads the history.
   If AI marking is unavailable, the self-assessment rubric is used instead so a test is never lost. */
(function () {
  "use strict";
  var D = window.IELTS_DATA;
  if (!D) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var TOTAL_LESSONS = $$(".ix-lesson").length || 16;
  var SKILLS = [["listening", "Listening"], ["reading", "Reading"], ["writing", "Writing"], ["speaking", "Speaking"]];

  /* ---------- storage ---------- */
  var KEY = "ix_v1", mem = null;
  function load() {
    if (mem) return mem;
    try { mem = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { mem = {}; }
    mem.lessons = mem.lessons || {}; mem.plan = mem.plan || {}; mem.results = mem.results || []; mem.drills = mem.drills || {};
    mem.track = D.tracks[mem.track] ? mem.track : null; mem.trackStart = mem.trackStart || {}; mem.target = mem.target || null;
    return mem;
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) {} if (window.IX_CLOUD) window.IX_CLOUD.queue(); }
  function track(name, props) { try { if (window.shTrack) window.shTrack(name, props || {}); } catch (e) {} }

  /* ---------- scoring ---------- */
  var L_TABLE = [[39, 9], [37, 8.5], [35, 8], [32, 7.5], [30, 7], [26, 6.5], [23, 6], [18, 5.5], [16, 5], [13, 4.5], [10, 4], [8, 3.5], [6, 3], [4, 2.5], [1, 2], [0, 0]];
  var R_TABLE = [[40, 9], [39, 8.5], [37, 8], [36, 7.5], [35, 7], [32, 6.5], [30, 6], [27, 5.5], [23, 5], [19, 4.5], [15, 4], [12, 3.5], [9, 3], [6, 2.5], [1, 2], [0, 0]];
  function toBand(raw, table, outOf) {
    var scaled = outOf && outOf !== 40 ? Math.round(raw * 40 / outOf) : raw;
    for (var i = 0; i < table.length; i++) if (scaled >= table[i][0]) return table[i][1];
    return 0;
  }
  function roundBand(x) { var f = Math.floor(x), d = x - f; return d < 0.25 ? f : d < 0.75 ? f + 0.5 : f + 1; }
  function fmtBand(b) { return b == null ? "-" : (b % 1 ? b.toFixed(1) : b.toFixed(1)); }
  function norm(s) { return String(s || "").toLowerCase().replace(/&/g, "and").replace(/[^a-z0-9@]/g, ""); }
  function isRight(given, answers) {
    var g = norm(given); if (!g) return false;
    return answers.some(function (a) { return norm(a) === g; });
  }

  /* ---------- dashboard ---------- */
  function best(skill) {
    var r = load().results.filter(function (x) { return x.skill === skill; });
    if (!r.length) return null;
    return r.reduce(function (a, b) { return b.band > a.band ? b : a; });
  }
  function renderDash() {
    var m = load(), sk = $("#ix-skills"); if (!sk) return;
    var bands = [];
    sk.innerHTML = SKILLS.map(function (s) {
      var b = best(s[0]); if (b) bands.push(b.band);
      return '<div class="ix-skill"><span>' + s[1] + '</span><b>' + (b ? fmtBand(b.band) : "-") + '</b><small>' + (b ? (b.raw != null ? b.raw + "/" + b.of + " correct" : b.src === "ai" ? "AI marked" : "self-assessed") : "not taken yet") + '</small><button type="button" data-ix-start="' + s[0] + '">' + (b ? "Retake" : "Start") + '</button></div>';
    }).join("");
    var ov = $("#ix-overall"), note = $("#ix-overall-note");
    if (bands.length === 4) { ov.textContent = fmtBand(roundBand(bands.reduce(function (a, b) { return a + b; }, 0) / 4)); note.textContent = "Average of your best band in each skill"; }
    else if (bands.length) { ov.textContent = fmtBand(roundBand(bands.reduce(function (a, b) { return a + b; }, 0) / bands.length)); note.textContent = "Based on " + bands.length + " of 4 skills so far"; }
    else { ov.textContent = "-"; note.textContent = "Take a test to see your band"; }
    var ln = Object.keys(m.lessons).filter(function (k) { return m.lessons[k]; }).length;
    $("#ix-lessons-n").textContent = ln + " / " + TOTAL_LESSONS; $("#ix-lessons-bar").style.width = Math.min(100, ln / TOTAL_LESSONS * 100) + "%";
    var tp = trackProgress();
    $("#ix-plan-l").textContent = tp ? D.tracks[m.track].name + ", day " + tp.day + " of " + tp.len : "Learning track";
    $("#ix-plan-n").textContent = tp ? tp.done + " / " + tp.total + " tasks" : "Not started";
    $("#ix-plan-bar").style.width = tp ? Math.min(100, tp.done / tp.total * 100) + "%" : "0%";
    var h = $("#ix-history");
    var rec = m.results.slice(-20).reverse();
    h.innerHTML = rec.length ? rec.map(function (r) {
      return "<li><b>" + esc(r.label) + (r.src === "ai" ? ' <span class="ix-mini-tag">AI</span>' : "") + "</b><span>" + fmtBand(r.band) + (r.raw != null ? " (" + r.raw + "/" + r.of + ")" : "") + "</span><time>" + new Date(r.date).toLocaleDateString() + "</time>" + (r.rid ? '<button type="button" class="ix-link-btn" data-report="' + r.rid + '">Feedback</button>' : "<i></i>") + "</li>";
    }).join("") : '<li class="ix-empty">No attempts yet. Your scores and AI feedback will appear here.</li>';
    var tg = $("#ix-target"); if (tg && document.activeElement !== tg) tg.value = m.target ? String(m.target) : "";
    renderChart(); renderCoach();
    $$("[data-best]").forEach(function (el) {
      var k = el.getAttribute("data-best"), txt = "";
      if (m.drills[k] != null) txt = "Best: " + m.drills[k] + "%";
      var b = best(k); if (b) txt = "Best band: " + fmtBand(b.band);
      el.textContent = txt;
    });
    $$(".ix-lesson").forEach(function (d) {
      var id = d.getAttribute("data-lesson"), done = !!m.lessons[id];
      d.classList.toggle("is-done", done);
      var b = $(".ix-done", d); if (b) b.textContent = done ? "Done. Mark as not done" : "Mark as done";
    });
  }
  function addResult(r) { r.date = Date.now(); load().results.push(r); tickPending("T:" + r.skill); save(); renderDash(); renderTracks(); track("ielts_result", { skill: r.skill, band: r.band, src: r.src || "auto" }); return r; }
  function guard(fn) { if (window.IX_CLOUD) return window.IX_CLOUD.require(fn); fn(); return true; }
  function cloud() { return window.IX_CLOUD && window.IX_CLOUD.signedIn() ? window.IX_CLOUD : null; }

  /* ---------- learning tracks ---------- */
  var ACT_LABEL = { L: "Open lesson", D: "Start drill", T: "Start" };
  function taskKey(tr, d, i) { return tr + ":" + d + ":" + i; }
  function taskDone(m, tr, d, i) {
    var task = D.tracks[tr].plan[d][i], act = task[1];
    if (act.indexOf("L:") === 0 && m.lessons[act.slice(2)]) return true;
    return !!m.plan[taskKey(tr, d, i)];
  }
  function trackProgress() {
    var m = load(), tr = m.track; if (!tr || !D.tracks[tr]) return null;
    var T = D.tracks[tr], done = 0, total = 0, firstOpen = -1;
    T.plan.forEach(function (day, d) {
      var all = true;
      day.forEach(function (_, i) { total++; if (taskDone(m, tr, d, i)) done++; else all = false; });
      if (!all && firstOpen < 0) firstOpen = d;
    });
    var start = m.trackStart[tr] || Date.now();
    var cal = Math.min(T.days, Math.max(1, Math.floor((Date.now() - start) / 86400000) + 1));
    return { done: done, total: total, len: T.days, day: cal, next: firstOpen < 0 ? T.days - 1 : firstOpen };
  }
  function actBtn(act, key) {
    if (!act) return "";
    var k = act.slice(0, 1), v = act.slice(2);
    var label = k === "T" ? (v === "full" ? "Start full test" : "Start " + v) : ACT_LABEL[k];
    return '<button type="button" class="ix-act" data-act="' + act + '" data-task="' + key + '">' + esc(label) + "</button>";
  }
  function renderTracks() {
    var el = $("#ix-tracks"); if (!el) return;
    var m = load(), tr = m.track, tp = trackProgress();
    var chooser = '<div class="ix-track-pick">' + ["fast", "medium", "slow"].map(function (k) {
      var T = D.tracks[k], n = T.plan.reduce(function (a, d) { return a + d.length; }, 0), on = tr === k;
      return '<div class="ix-tcard' + (on ? " on" : "") + '"><span class="ix-tag">' + T.days + " days</span><h3>" + esc(T.name) + "</h3><p>" + esc(T.who) + '</p><ul class="ix-mini"><li>' + esc(T.pace) + "</li><li>" + n + ' tasks</li></ul><button type="button" class="btn ' + (on ? "ix-btn-ghost" : "ix-btn-main") + '" data-track="' + k + '"' + (on ? " disabled" : "") + ">" + (on ? "Current track" : m.trackStart[k] ? "Resume this track" : "Start this track") + "</button></div>";
    }).join("") + "</div>";
    if (!tp) { el.innerHTML = chooser; return; }
    var T = D.tracks[tr], behind = tp.day - 1 > tp.next ? tp.day - 1 - tp.next : 0;
    var head = '<div class="ix-track-head"><div><span class="ix-tag">' + esc(T.name) + ", " + T.days + ' days</span><h3>Day ' + tp.day + " of " + tp.len + '</h3><p>' + (tp.done === tp.total ? "Track complete. Well done. Take the full mock test again to check your band." : behind ? "You are " + behind + " day" + (behind > 1 ? "s" : "") + " behind. Pick up at day " + (tp.next + 1) + "." : "Next up: day " + (tp.next + 1) + ".") + '</p></div><div class="ix-track-meter"><b>' + Math.round(tp.done / tp.total * 100) + '%</b><span>' + tp.done + " of " + tp.total + ' tasks</span><i><em style="width:' + (tp.done / tp.total * 100) + '%"></em></i></div><div class="ix-track-tools"><button type="button" class="ix-link-btn" data-track-switch>Change track</button><button type="button" class="ix-link-btn" data-track-restart>Restart this track</button></div></div>';
    var days = T.plan.map(function (day, d) {
      var allDone = day.every(function (_, i) { return taskDone(m, tr, d, i); });
      var open = d === tp.next;
      return '<details class="ix-day' + (allDone ? " is-done" : "") + (open ? " is-next" : "") + '"' + (open ? " open" : "") + '><summary><b>Day ' + (d + 1) + '</b><span>' + day.length + " task" + (day.length > 1 ? "s" : "") + (allDone ? ", done" : "") + "</span></summary><ul>" + day.map(function (task, i) {
        var key = taskKey(tr, d, i), done = taskDone(m, tr, d, i);
        return '<li class="' + (done ? "done" : "") + '"><label><input type="checkbox" data-tick="' + key + '"' + (done ? " checked" : "") + "><span>" + esc(task[0]) + "</span></label>" + actBtn(task[1], key) + "</li>";
      }).join("") + "</ul></details>";
    }).join("");
    el.innerHTML = head + '<div class="ix-days">' + days + '</div><div class="ix-track-other" hidden>' + chooser + "</div>";
  }
  function setTrack(k) {
    if (!D.tracks[k]) return;
    var m = load(); m.track = k; if (!m.trackStart[k]) m.trackStart[k] = Date.now();
    save(); renderTracks(); renderDash(); track("ielts_track", { track: k });
  }
  function tickPending(what) {
    var key = run.task; if (!key) return;
    var parts = key.split(":"), task = D.tracks[parts[0]] && D.tracks[parts[0]].plan[+parts[1]] && D.tracks[parts[0]].plan[+parts[1]][+parts[2]];
    if (!task) return;
    var act = task[1];
    if (act === what || (act === "T:full" && what === "T:writing" && run.flow === "full")) { load().plan[key] = true; run.task = null; }
  }

  /* ---------- speech (listening audio) ---------- */
  var synth = window.speechSynthesis || null, voiceCache = null;
  function voices() {
    if (!synth) return [];
    var v = synth.getVoices().filter(function (x) { return /^en[-_]/i.test(x.lang); });
    if (v.length) voiceCache = v;
    return voiceCache || [];
  }
  if (synth && "onvoiceschanged" in synth) synth.onvoiceschanged = voices;
  function pickVoice(kind) {
    var v = voices(); if (!v.length) return null;
    var fem = /female|samantha|karen|serena|moira|tessa|kate|victoria|fiona|libby|sonia|natasha|zira|aria|jenny|susan|hazel|google uk english female|google us english/i;
    var mal = /male|daniel|arthur|oliver|alex|fred|rishi|george|ryan|guy|david|mark|thomas|google uk english male/i;
    var gb = v.filter(function (x) { return /en[-_](gb|au|ie|nz)/i.test(x.lang); });
    var pool = gb.length ? gb : v;
    var f = pool.filter(function (x) { return fem.test(x.name) && !/male/i.test(x.name.replace(/female/i, "")); });
    var m = pool.filter(function (x) { return mal.test(x.name) && !/female/i.test(x.name); });
    if (kind === "m1") return m[0] || v.filter(function (x) { return mal.test(x.name); })[0] || pool[0];
    if (kind === "f2") return f[1] || v.filter(function (x) { return fem.test(x.name); })[1] || f[0] || pool[1] || pool[0];
    return f[0] || pool[0];
  }
  var player = { lines: [], i: 0, on: false, onEnd: null, rate: 0.95 };
  function speakLines(lines, voicesMap, onEnd, onLine) {
    stopSpeech();
    if (!synth) { if (onEnd) onEnd(false); return; }
    player.lines = lines; player.i = 0; player.on = true; player.onEnd = onEnd;
    var next = function () {
      if (!player.on) return;
      if (player.i >= player.lines.length) { player.on = false; if (onEnd) onEnd(true); return; }
      var ln = player.lines[player.i++], kind = voicesMap ? voicesMap[ln[0]] : "f1";
      var u = new SpeechSynthesisUtterance(ln[1]);
      var vv = pickVoice(kind); if (vv) { u.voice = vv; u.lang = vv.lang; } else u.lang = "en-GB";
      u.rate = player.rate; u.pitch = kind === "m1" ? 0.9 : kind === "f2" ? 1.12 : 1;
      u.onend = function () { setTimeout(next, 350); };
      u.onerror = function () { setTimeout(next, 50); };
      if (onLine) onLine(player.i - 1);
      synth.speak(u);
    };
    setTimeout(next, 200);
  }
  function stopSpeech() { player.on = false; if (synth) { try { synth.cancel(); } catch (e) {} } }

  /* ---------- question rendering ---------- */
  function gapInput(n, boxOpts) {
    if (boxOpts) {
      return '<span class="ix-gap"><b>' + n + '</b><select data-q="' + n + '" aria-label="Question ' + n + '"><option value=""></option>' + Object.keys(boxOpts).map(function (k) { return '<option value="' + k + '">' + k + '</option>'; }).join("") + '</select></span>';
    }
    return '<span class="ix-gap"><b>' + n + '</b><input type="text" data-q="' + n + '" autocomplete="off" spellcheck="false" aria-label="Question ' + n + '"></span>';
  }
  function renderGroup(g) {
    var h = '<div class="ix-group"><p class="ix-instr">' + esc(g.instr) + '</p>';
    if (g.type === "gap" || g.type === "gapbox") {
      if (g.box) h += '<div class="ix-box">' + Object.keys(g.box).map(function (k) { return "<span><b>" + k + "</b> " + esc(g.box[k]) + "</span>"; }).join("") + "</div>";
      h += g.html.replace(/\{\{(\d+)\}\}/g, function (_, n) { return gapInput(n, g.box); });
    } else if (g.type === "mcq") {
      h += g.items.map(function (it) {
        return '<fieldset class="ix-q" id="ixq-' + it.n + '"><legend><b>' + it.n + '</b> ' + esc(it.q) + '</legend>' + it.opts.map(function (o, i) {
          var L = "ABC"[i];
          return '<label><input type="radio" name="q' + it.n + '" value="' + L + '" data-q="' + it.n + '"><span><b>' + L + '</b> ' + esc(o) + '</span></label>';
        }).join("") + "</fieldset>";
      }).join("");
    } else if (g.type === "tfng") {
      h += g.items.map(function (it) {
        return '<fieldset class="ix-q ix-tf" id="ixq-' + it.n + '"><legend><b>' + it.n + '</b> ' + esc(it.q) + '</legend>' + ["TRUE", "FALSE", "NOT GIVEN"].map(function (o) {
          return '<label><input type="radio" name="q' + it.n + '" value="' + o + '" data-q="' + it.n + '"><span>' + o + '</span></label>';
        }).join("") + "</fieldset>";
      }).join("");
    } else if (g.type === "match") {
      var keys = Object.keys(g.options);
      h += '<div class="ix-box ix-box-list">' + keys.map(function (k) { return "<span><b>" + k + "</b> " + esc(g.options[k]) + "</span>"; }).join("") + "</div>";
      h += g.items.map(function (it) {
        return '<div class="ix-q ix-match" id="ixq-' + it.n + '"><label><b>' + it.n + '</b> <span>' + esc(it.q) + '</span><select data-q="' + it.n + '"><option value="">Choose</option>' + keys.map(function (k) { return '<option value="' + k + '">' + k + '</option>'; }).join("") + "</select></label></div>";
      }).join("");
    }
    return h + "</div>";
  }
  function keyOf(groups) {
    var k = {};
    groups.forEach(function (g) {
      if (g.answers) Object.keys(g.answers).forEach(function (n) { k[n] = g.answers[n]; });
      if (g.items) g.items.forEach(function (it) { k[it.n] = [it.ans]; });
    });
    return k;
  }
  function readAnswers(root) {
    var a = {};
    $$("[data-q]", root).forEach(function (el) {
      var n = el.getAttribute("data-q");
      if (el.type === "radio") { if (el.checked) a[n] = el.value; }
      else if (el.value) a[n] = el.value.trim();
    });
    return a;
  }
  function qNav(nums, root) {
    var nav = $("#ix-qnav");
    nav.innerHTML = nums.map(function (n) { return '<button type="button" data-goto="' + n + '">' + n + "</button>"; }).join("");
    nav.hidden = false;
    var upd = function () { var a = readAnswers(root); $$("button", nav).forEach(function (b) { b.classList.toggle("on", !!a[b.getAttribute("data-goto")]); }); };
    root.addEventListener("input", upd); root.addEventListener("change", upd); upd();
  }

  /* ---------- runner shell ---------- */
  var run = { timer: null, end: 0, onTime: null, flow: null, cleanup: null, task: null };
  function openRunner(title) {
    var r = $("#ix-run"); $("#ix-run-title").textContent = title;
    ["#ix-run-body", "#ix-qnav"].forEach(function (sel) { var o = $(sel), n = o.cloneNode(false); o.parentNode.replaceChild(n, o); });
    $("#ix-qnav").hidden = true;
    $("#ix-submit").hidden = false; $("#ix-submit").textContent = "Submit";
    r.hidden = false; document.documentElement.classList.add("ix-lock");
    $("#ix-run-body").scrollTop = 0;
  }
  function closeRunner() {
    stopTimer(); stopSpeech(); if (run.cleanup) { try { run.cleanup(); } catch (e) {} run.cleanup = null; }
    $("#ix-run").hidden = true; document.documentElement.classList.remove("ix-lock"); run.flow = null; run.task = null; renderDash(); renderTracks();
  }
  function startTimer(min, onTime) {
    stopTimer(); run.end = Date.now() + min * 60000; run.onTime = onTime;
    var t = $("#ix-timer");
    var tick = function () {
      var left = Math.max(0, run.end - Date.now()), s = Math.ceil(left / 1000);
      t.textContent = Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2) + " left";
      t.classList.toggle("warn", s <= 300);
      if (left <= 0) { stopTimer(); if (run.onTime) run.onTime(); }
    };
    tick(); run.timer = setInterval(tick, 500);
  }
  function stopTimer() { if (run.timer) clearInterval(run.timer); run.timer = null; $("#ix-timer").textContent = ""; }
  function setSubmit(label, fn) { var b = $("#ix-submit"); b.hidden = false; b.textContent = label; b.onclick = fn; }

  /* ---------- listening ---------- */
  function listening(next) {
    var L = D.listening, plays = {}, practice = false;
    openRunner(L.title);
    var body = $("#ix-run-body");
    body.innerHTML = '<div class="ix-split ix-listen"><aside class="ix-audio">' +
      '<h3>Audio</h3><p class="ix-muted">Each part plays once in test mode, like the real test. Read the questions for that part first, then press play.</p>' +
      (synth ? "" : '<p class="ix-warn">Your browser cannot play the audio. Open this page in Chrome, Edge or Safari, or switch on practice mode to read the transcripts.</p>') +
      L.parts.map(function (p, i) {
        return '<div class="ix-part" data-part="' + i + '"><div><b>' + p.name + '</b><small>' + esc(p.context) + '</small></div><button type="button" class="ix-play" data-play="' + i + '">Play</button></div>';
      }).join("") +
      '<label class="ix-switch"><input type="checkbox" id="ix-practice"><span>Practice mode: replay audio and show transcripts after submitting</span></label>' +
      '<label class="ix-rate">Speed <select id="ix-rate"><option value="0.85">Slower</option><option value="0.95" selected>Normal</option><option value="1.05">Faster</option></select></label>' +
      '<p class="ix-now" id="ix-now" aria-live="polite"></p></aside>' +
      '<div class="ix-qs" id="ix-qs">' + L.parts.map(function (p, i) {
        return '<section class="ix-qpart" id="ix-lp' + i + '"><h3>' + p.name + ': questions ' + (i * 10 + 1) + ' to ' + (i * 10 + 10) + '</h3>' + p.groups.map(renderGroup).join("") + "</section>";
      }).join("") + "</div></div>";
    var qs = $("#ix-qs");
    qNav(range(1, 40), qs);
    $("#ix-practice").onchange = function () { practice = this.checked; refreshPlay(); };
    $("#ix-rate").onchange = function () { player.rate = parseFloat(this.value); };
    function refreshPlay() {
      $$(".ix-play", body).forEach(function (b) {
        var i = b.getAttribute("data-play");
        if (!practice && plays[i]) { b.disabled = true; b.textContent = "Played"; } else if (!b.classList.contains("is-on")) { b.disabled = false; b.textContent = plays[i] ? "Replay" : "Play"; }
      });
    }
    body.addEventListener("click", function (e) {
      var b = e.target.closest("[data-play]"); if (!b) return;
      var i = +b.getAttribute("data-play"), p = L.parts[i];
      if (b.classList.contains("is-on")) { stopSpeech(); b.classList.remove("is-on"); $("#ix-now").textContent = ""; refreshPlay(); return; }
      $$(".ix-play.is-on", body).forEach(function (x) { x.classList.remove("is-on"); });
      stopSpeech(); plays[i] = true; b.classList.add("is-on"); b.textContent = "Stop";
      $("#ix-lp" + i).scrollIntoView({ behavior: "smooth", block: "start" });
      $("#ix-now").textContent = "Playing " + p.name + "...";
      track("ielts_listen_play", { part: i + 1 });
      speakLines(p.script, p.voices, function (ok) {
        b.classList.remove("is-on"); $("#ix-now").textContent = ok ? p.name + " finished." : "";
        refreshPlay();
      });
    });
    var key = {}; L.parts.forEach(function (p) { Object.assign(key, keyOf(p.groups)); });
    var finish = function () {
      stopSpeech(); stopTimer();
      var a = readAnswers(qs), raw = 0, rows = [];
      range(1, 40).forEach(function (n) { var ok = isRight(a[n], key[n]); if (ok) raw++; rows.push([n, a[n] || "", key[n][0], ok, key[n]]); });
      var band = toBand(raw, L_TABLE);
      var res = addResult({ skill: "listening", label: "Listening, Mock 1", band: band, raw: raw, of: 40 });
      var types = {}; L.parts.forEach(function (p) { Object.assign(types, qTypes(p.groups)); });
      var aiP = objectiveAI("listening", res, rows, types);
      var transcripts = '<details class="ix-trans"><summary>Show transcripts</summary>' + L.parts.map(function (p) {
        return "<h4>" + p.name + "</h4>" + p.script.map(function (l) { return "<p><b>" + l[0] + ":</b> " + esc(l[1]) + "</p>"; }).join("");
      }).join("") + "</details>";
      if (next) return next({ skill: "listening", band: band, raw: raw, rows: rows, extra: transcripts, ai: aiP });
      showResult("Listening result", band, raw, 40, rows, transcripts, aiP);
    };
    setSubmit("Submit answers", function () { if (confirmSubmit(qs, 40)) finish(); });
    startTimer(L.minutes, finish);
  }

  /* ---------- reading ---------- */
  function reading(next) {
    var R = D.reading;
    openRunner(R.title);
    var body = $("#ix-run-body"), first = 1;
    body.innerHTML = '<div class="ix-sectabs" role="tablist">' + R.sections.map(function (s, i) {
      return '<button type="button" role="tab" data-sec="' + i + '"' + (i ? "" : ' class="on"') + '>' + s.name + "</button>";
    }).join("") + '</div><div class="ix-split ix-read" id="ix-read">' + R.sections.map(function (s, i) {
      var qa = first; first += s.groups.reduce(function (a, g) { return a + (g.items ? g.items.length : Object.keys(g.answers).length); }, 0);
      return '<div class="ix-secpane" data-pane="' + i + '"' + (i ? " hidden" : "") + '><article class="ix-passage"><a class="ix-jump" href="#ix-sq' + i + '">Jump to questions</a>' + s.texts.map(function (t) {
        return "<h3>" + esc(t.title) + "</h3>" + t.html;
      }).join("") + '</article><div class="ix-qs" id="ix-sq' + i + '"><h3>' + s.name + ": questions " + qa + " to " + (first - 1) + "</h3>" + s.groups.map(renderGroup).join("") + "</div></div>";
    }).join("") + "</div>";
    var wrap = $("#ix-read");
    var show = function (i) {
      $$("[data-sec]", body).forEach(function (b) { b.classList.toggle("on", +b.getAttribute("data-sec") === i); });
      $$("[data-pane]", body).forEach(function (p) { p.hidden = +p.getAttribute("data-pane") !== i; });
    };
    body.addEventListener("click", function (e) { var b = e.target.closest("[data-sec]"); if (b) show(+b.getAttribute("data-sec")); });
    qNav(range(1, 40), wrap);
    $("#ix-qnav").addEventListener("click", function (e) {
      var b = e.target.closest("[data-goto]"); if (!b) return;
      var n = +b.getAttribute("data-goto"), el = $('[data-q="' + n + '"]', wrap), pane = el && el.closest("[data-pane]");
      if (pane) show(+pane.getAttribute("data-pane"));
    }, true);
    var key = {}; R.sections.forEach(function (s) { Object.assign(key, keyOf(s.groups)); });
    var finish = function () {
      stopTimer();
      var a = readAnswers(wrap), raw = 0, rows = [];
      range(1, 40).forEach(function (n) { var ok = isRight(a[n], key[n]); if (ok) raw++; rows.push([n, a[n] || "", key[n][0], ok, key[n]]); });
      var band = toBand(raw, R_TABLE);
      var res = addResult({ skill: "reading", label: "Reading (General), Mock 1", band: band, raw: raw, of: 40 });
      var types = {}; R.sections.forEach(function (sec) { Object.assign(types, qTypes(sec.groups)); });
      var aiP = objectiveAI("reading", res, rows, types);
      if (next) return next({ skill: "reading", band: band, raw: raw, rows: rows, ai: aiP });
      showResult("Reading result", band, raw, 40, rows, "", aiP);
    };
    setSubmit("Submit answers", function () { if (confirmSubmit(wrap, 40)) finish(); });
    startTimer(R.minutes, finish);
  }

  /* ---------- writing ---------- */
  var LINKERS = ["also", "as well as", "to make matters worse", "first of all", "in fact", "however", "therefore", "in addition", "moreover", "furthermore", "although", "as a result", "on the other hand", "for example", "for instance", "in conclusion", "to sum up", "because", "while", "whereas", "firstly", "secondly", "finally", "overall", "consequently", "despite", "in contrast", "such as"];
  var STOP = "the a an and or but of to in on at for with is are was were be been it this that i you we they he she my our your their as by from not have has had will would can could should do does did so if than then there which who what when also very more most some any all".split(" ");
  function analyse(text, task, tone) {
    var t = text.trim(), words = t ? t.split(/\s+/).length : 0, min = task === 1 ? 150 : 250, tips = [];
    var paras = t ? t.split(/\n\s*\n+/).filter(function (p) { return p.trim(); }).length : 0;
    var low = " " + t.toLowerCase().replace(/[^a-z' \n]/g, " ") + " ";
    tips.push([words >= min, words + " words (minimum " + min + ")" + (words < min ? ". Under the minimum costs marks." : words > min + 90 ? ". Longer than needed; spend the time checking." : ".")]);
    tips.push([paras >= (task === 1 ? 3 : 4), paras + " paragraphs" + (paras < (task === 1 ? 3 : 4) ? ". Use a blank line between paragraphs; aim for " + (task === 1 ? "3 to 5" : "4 to 5") + "." : ".")]);
    var used = LINKERS.filter(function (l) { return low.indexOf(" " + l + " ") > -1 || low.indexOf(" " + l + ",") > -1; });
    tips.push([used.length >= 3, used.length + " different linking words" + (used.length ? " (" + used.slice(0, 6).join(", ") + ")" : "") + (used.length < 3 ? ". Add a few to connect ideas." : ".")]);
    var freq = {}; low.split(/\s+/).forEach(function (w) { if (w.length > 3 && STOP.indexOf(w) < 0) freq[w] = (freq[w] || 0) + 1; });
    var rep = Object.keys(freq).filter(function (w) { return freq[w] >= (task === 1 ? 4 : 6); }).sort(function (a, b) { return freq[b] - freq[a]; }).slice(0, 4);
    tips.push([!rep.length, rep.length ? "Repeated often: " + rep.map(function (w) { return w + " (" + freq[w] + ")"; }).join(", ") + ". Try synonyms." : "No heavily repeated words."]);
    var sents = t.split(/[.!?]+/).filter(function (s) { return s.trim().split(/\s+/).length > 2; });
    var longS = sents.filter(function (s) { return s.trim().split(/\s+/).length > 35; }).length;
    if (sents.length) tips.push([longS === 0, sents.length + " sentences" + (longS ? ", " + longS + " very long (over 35 words). Split them to reduce errors." : ".")]);
    if (task === 1) {
      var formal = /formal/i.test(tone) && !/semi/i.test(tone), informal = /^informal/i.test(tone);
      var contr = (t.match(/\b\w+'(t|m|re|ve|ll|d)\b/gi) || []).length;
      if (formal) {
        var faith = /yours faithfully/i.test(t), sinc = /yours sincerely/i.test(t), sirm = /dear sir or madam/i.test(t);
        tips.push([(sirm && faith) || (!sirm && sinc), sirm ? (faith ? "Dear Sir or Madam ... Yours faithfully: correct pair." : "After Dear Sir or Madam, close with Yours faithfully.") : (sinc ? "Named greeting with Yours sincerely: correct pair." : "Close a formal letter with Yours faithfully (no name) or Yours sincerely (named).")]);
        tips.push([contr === 0, contr ? contr + " contractions (e.g. I'm, don't). Avoid them in a formal letter." : "No contractions: good for a formal letter."]);
      } else if (informal) {
        tips.push([!/yours faithfully|dear sir or madam/i.test(t), /yours faithfully|dear sir or madam/i.test(t) ? "Too formal for a friend. Use Dear [name] and Best wishes." : "Greeting and closing suit an informal letter."]);
      }
      tips.push([/^dear |^hi /im.test(t), /^dear |^hi /im.test(t) ? "Starts with a greeting." : "Start with a greeting such as Dear ...,"]);
    } else {
      tips.push([/in conclusion|to sum up|to conclude|overall,|in summary/i.test(t), /in conclusion|to sum up|to conclude|overall,|in summary/i.test(t) ? "Has a clear conclusion." : "Add a short conclusion (In conclusion, ...)."]);
      tips.push([/\b(i believe|i think|in my (opinion|view)|i agree|i disagree|i would argue)\b/i.test(t), /\b(i believe|i think|in my (opinion|view)|i agree|i disagree|i would argue)\b/i.test(t) ? "Your position is stated." : "State your opinion clearly (In my view, ...)."]);
    }
    return { words: words, tips: tips };
  }
  var CRIT_W = [["ta", "Task Achievement / Response", "Did you cover every part of the task with a clear purpose or position?"], ["cc", "Coherence and Cohesion", "Clear paragraphs, logical order, natural linking."], ["lr", "Lexical Resource", "Range and accuracy of vocabulary, spelling."], ["gr", "Grammatical Range and Accuracy", "Mix of sentence types, few errors."]];
  var GUIDE = { 9: "Fully, naturally, almost no errors", 8: "Very well, rare small slips", 7: "Well, a few errors that don't block meaning", 6: "Adequately, some errors and awkward parts", 5: "Partly, frequent errors, some confusion", 4: "Poorly, many errors, hard to follow" };
  function rubric(prefix, crit) {
    return '<div class="ix-rubric">' + crit.map(function (c) {
      return '<label><span><b>' + c[1] + '</b><small>' + c[2] + '</small></span><select data-r="' + prefix + c[0] + '"><option value="">Rate</option>' + [9, 8, 7, 6, 5, 4].map(function (b) { return '<option value="' + b + '">' + b + ": " + GUIDE[b] + "</option>"; }).join("") + "</select></label>";
    }).join("") + "</div>";
  }
  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
  function writing(next, opts) {
    var W = D.writing, t1 = (opts && opts.t1) || W.task1[0], t2 = (opts && opts.t2) || W.task2[0];
    openRunner("Writing (General Training)");
    var body = $("#ix-run-body");
    var task = function (n, p) {
      var head = n === 1 ? "<p><b>Task 1.</b> You should spend about 20 minutes on this task. " + esc(p.prompt) + " Write a letter. In your letter:</p><ul>" + p.bullets.map(function (b) { return "<li>" + esc(b) + "</li>"; }).join("") + "</ul><p>Write at least 150 words. You do NOT need to write any addresses. Begin your letter as follows: <b>" + esc(p.open) + "</b></p>"
        : "<p><b>Task 2.</b> You should spend about 40 minutes on this task. Write about the following topic:</p><blockquote>" + esc(p.prompt) + "</blockquote><p>Give reasons for your answer and include any relevant examples from your own knowledge or experience. Write at least 250 words.</p>";
      var list = n === 1 ? W.task1 : W.task2;
      return '<div class="ix-wpane" data-wtask="' + n + '"' + (n === 2 ? " hidden" : "") + '><div class="ix-prompt">' + '<label class="ix-swap">Prompt <select data-swap="' + n + '">' + list.map(function (x) { return '<option value="' + x.id + '"' + (x.id === p.id ? " selected" : "") + ">" + esc((x.tone || x.type) + ": " + x.prompt.slice(0, 60)) + "...</option>"; }).join("") + "</select></label>" + head + '</div><div class="ix-editor"><textarea data-w="' + n + '" spellcheck="false" placeholder="Start writing here. Leave a blank line between paragraphs."></textarea><div class="ix-wc"><span data-wc="' + n + '">0 words</span><small>Spellcheck is off, as in the test.</small></div></div></div>';
    };
    body.innerHTML = '<div class="ix-sectabs"><button type="button" data-wt="1" class="on">Task 1: letter</button><button type="button" data-wt="2">Task 2: essay</button></div>' + task(1, t1) + task(2, t2);
    var cur = { 1: t1, 2: t2 };
    body.addEventListener("click", function (e) {
      var b = e.target.closest("[data-wt]"); if (!b) return; var n = b.getAttribute("data-wt");
      $$("[data-wt]", body).forEach(function (x) { x.classList.toggle("on", x === b); });
      $$("[data-wtask]", body).forEach(function (p) { p.hidden = p.getAttribute("data-wtask") !== n; });
    });
    body.addEventListener("input", function (e) {
      var ta = e.target.closest("[data-w]"); if (!ta) return;
      var n = ta.getAttribute("data-w"), w = ta.value.trim() ? ta.value.trim().split(/\s+/).length : 0, min = n === "1" ? 150 : 250;
      var el = $('[data-wc="' + n + '"]', body); el.textContent = w + " words"; el.classList.toggle("ok", w >= min);
    });
    body.addEventListener("change", function (e) {
      var s = e.target.closest("[data-swap]"); if (!s) return;
      var n = +s.getAttribute("data-swap"), list = n === 1 ? W.task1 : W.task2, p = list.filter(function (x) { return x.id === s.value; })[0];
      var ta = $('[data-w="' + n + '"]', body), keep = ta.value;
      var pane = $('[data-wtask="' + n + '"]', body), tmp = document.createElement("div"); tmp.innerHTML = task(n, p);
      var np = tmp.firstChild; np.hidden = pane.hidden; pane.replaceWith(np); $('[data-w="' + n + '"]', body).value = keep; cur[n] = p;
    });
    var model = function (id) { return D.writing.models[id] ? '<details class="ix-model"><summary>Show a band 8 model answer</summary><pre>' + esc(D.writing.models[id]) + "</pre></details>" : '<p class="ix-muted">No model answer for this prompt yet. Compare with the model for the first prompt in the bank.</p>'; };
    var finish = function () {
      stopTimer();
      var txt1 = $('[data-w="1"]', body).value, txt2 = $('[data-w="2"]', body).value;
      var c = cloud();
      if (!c) return selfScore(txt1, txt2, "");
      $("#ix-qnav").hidden = true; $("#ix-submit").hidden = true;
      body.innerHTML = aiLoading("Marking your writing", "The AI examiner is reading your letter and essay against the four official criteria. This usually takes 20 to 40 seconds.");
      body.scrollTop = 0;
      var payload = { task1: { prompt: cur[1].prompt, bullets: cur[1].bullets, tone: cur[1].tone, text: txt1 }, task2: { prompt: cur[2].prompt, text: txt2 } };
      var send = function () {
      body.innerHTML = aiLoading("Marking your writing", "The AI examiner is reading your letter and essay against the four official criteria. This usually takes 20 to 40 seconds.");
      c.api("assess/writing", { method: "POST", body: JSON.stringify(payload) }).then(function (j) {
        if (j._status === 401) {
          body.innerHTML = '<div class="ix-result"><p class="ix-warn">Your session ended before we could mark this. Sign in again and it will be marked straight away; your letter and essay are kept.</p><button type="button" class="btn ix-btn-main" id="ix-resend">Sign in and mark my writing</button></div>';
          $("#ix-resend").onclick = function () { c.reauth(send); };
          c.reauth(send); return;
        }
        if (!j.ok) return selfScore(txt1, txt2, j.error || "AI marking is not available right now.");
        var rep = j.report, t1 = rep.tasks[0].crit, t2 = rep.tasks[1].crit;
        var mix = function (a, b) { return Math.round(((a || 0) + 2 * (b || 0)) / 3 * 2) / 2; };
        addResult({ skill: "writing", label: "Writing (AI marked)", band: rep.band, raw: null, rid: rep.id, src: "ai", crit: { ta: mix(t1.ta, t2.tr), cc: mix(t1.cc, t2.cc), lr: mix(t1.lr, t2.lr), gr: mix(t1.gr, t2.gr) } });
        body.innerHTML = renderWritingReport(rep, { model1: model(cur[1].id), model2: model(cur[2].id) });
        body.scrollTop = 0;
        if (next) setSubmit("See full test result", function () { next({ skill: "writing", band: rep.band }); });
        else setSubmit("Close", closeRunner);
      }).catch(function () { selfScore(txt1, txt2, "We could not reach the AI examiner. Check your connection."); });
      };
      send();
    };
    var selfScore = function (txt1, txt2, notice) {
      var a1 = analyse(txt1, 1, cur[1].tone), a2 = analyse(txt2, 2);
      var checks = function (a) { return '<ul class="ix-checks">' + a.tips.map(function (t) { return '<li class="' + (t[0] ? "ok" : "no") + '">' + esc(t[1]) + "</li>"; }).join("") + "</ul>"; };
      $("#ix-qnav").hidden = true;
      body.innerHTML = '<div class="ix-result">' + (notice ? '<p class="ix-warn">' + esc(notice) + " Your answers are safe: score them yourself below.</p>" : "") + '<h2>Writing: check and self-score</h2><p class="ix-muted">Writing is marked by examiners, so this step is honest self-assessment. Read your answer against each criterion, choose the band that fits, and the estimate updates instantly. Task 2 counts double, as in the real test.</p>' +
        '<div class="ix-wres"><section><h3>Task 1: letter</h3>' + checks(a1) + rubric("t1", CRIT_W) + model(cur[1].id) + '<details class="ix-model"><summary>Your letter</summary><pre>' + esc(txt1 || "(empty)") + "</pre></details></section>" +
        '<section><h3>Task 2: essay</h3>' + checks(a2) + rubric("t2", CRIT_W) + model(cur[2].id) + '<details class="ix-model"><summary>Your essay</summary><pre>' + esc(txt2 || "(empty)") + "</pre></details></section></div>" +
        '<div class="ix-band-live"><span>Estimated Writing band</span><b id="ix-wband">-</b><button type="button" class="btn ix-btn-main" id="ix-wsave" disabled>Save result</button></div></div>';
      var calc = function () {
        var g = function (p) { var v = CRIT_W.map(function (c) { return +($('[data-r="' + p + c[0] + '"]', body).value || 0); }); return v.every(Boolean) ? v.reduce(function (a, b) { return a + b; }, 0) / 4 : null; };
        var b1 = g("t1"), b2 = g("t2"), out = null;
        if (b1 != null && b2 != null) out = roundBand((b1 + 2 * b2) / 3);
        $("#ix-wband").textContent = out == null ? "-" : fmtBand(out); $("#ix-wsave").disabled = out == null; return out;
      };
      body.addEventListener("change", calc);
      $("#ix-wsave").onclick = function () {
        var b = calc(); if (b == null) return;
        addResult({ skill: "writing", label: "Writing (self-assessed)", band: b, raw: null, src: "self" });
        if (next) return next({ skill: "writing", band: b });
        this.textContent = "Saved"; this.disabled = true;
      };
      setSubmit("Close", closeRunner);
      if (next) $("#ix-submit").hidden = true;
      body.scrollTop = 0;
    };
    setSubmit("Finish writing", function () {
      var w1 = $('[data-w="1"]', body).value.trim(), w2 = $('[data-w="2"]', body).value.trim();
      if ((!w1 || !w2) && !confirm("One of the tasks is empty. Finish anyway?")) return;
      finish();
    });
    startTimer(60, finish);
  }

  /* ---------- speaking ---------- */
  var CRIT_S = [["fc", "Fluency and Coherence", "Speak at length without long pauses; ideas connect."], ["lr", "Lexical Resource", "Range of words, paraphrase when stuck."], ["gr", "Grammatical Range and Accuracy", "Mix of structures, few errors."], ["pr", "Pronunciation", "Easy to understand, natural stress and rhythm."]];
  function speaking() {
    var S = D.speaking, p1 = pick(S.part1), p1b = pick(S.part1.filter(function (x) { return x !== p1; })), card = pick(S.part2);
    openRunner("Speaking test");
    var body = $("#ix-run-body"), stream = null, step = 0, cd = null;
    var rec = null, recIdx = -1, recStart = 0, chunks = [], parts = [null, null, null], urls = [];
    var PART_NAMES = ["Part 1: interview", "Part 2: long turn", "Part 3: discussion"];
    var partQs = [p1.qs.concat(p1b.qs), [card.card + " You should say: " + card.points.join("; ")], card.p3];
    var canRec = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder);
    var mime = (function () {
      if (!canRec || !MediaRecorder.isTypeSupported) return "";
      var c = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"];
      for (var i = 0; i < c.length; i++) if (MediaRecorder.isTypeSupported(c[i])) return c[i];
      return "";
    })();
    function stopPart() {
      return new Promise(function (done) {
        if (!rec || rec.state === "inactive") { done(); return; }
        var idx = recIdx, started = recStart, r = rec;
        r.onstop = function () {
          var type = (chunks[0] && chunks[0].type) || mime || "audio/webm";
          parts[idx] = { blob: new Blob(chunks, { type: type }), seconds: (Date.now() - started) / 1000 };
          chunks = []; done();
        };
        try { r.stop(); } catch (e) { done(); }
        rec = null; recIdx = -1;
      });
    }
    function startPart(i) {
      if (!stream) return;
      stopPart().then(function () {
        chunks = [];
        try { rec = new MediaRecorder(stream, mime ? { mimeType: mime, audioBitsPerSecond: 32000 } : { audioBitsPerSecond: 32000 }); }
        catch (e) { try { rec = new MediaRecorder(stream); } catch (e2) { rec = null; return; } }
        rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
        rec.start(1000); recIdx = i; recStart = Date.now();
        var dot = $("#ix-recdot"); if (dot) dot.hidden = false;
      });
    }
    run.cleanup = function () {
      if (cd) clearInterval(cd);
      try { if (rec && rec.state !== "inactive") rec.stop(); } catch (e) {}
      if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
      urls.forEach(function (u) { try { URL.revokeObjectURL(u); } catch (e) {} });
    };
    var recBadge = '<p class="ix-recdot" id="ix-recdot" hidden><i></i>Recording</p>';
    var steps = [
      function () {
        return '<div class="ix-speak"><span class="ix-tag">Before you start</span><h2>Speaking test, about 14 minutes</h2>' +
          (canRec ? "<p>Answer out loud as if an examiner were with you. Each part is recorded, turned into text and marked by AI on fluency, vocabulary, grammar and pronunciation. Your audio is used only to make the transcript and is never stored.</p><p class=\"ix-muted\">Use a quiet room. When you press Start, allow microphone access.</p>"
            : '<p class="ix-warn">This browser cannot record audio, so AI marking is not possible here. You can still practise with the timers and score yourself. For AI marking, use Chrome, Edge, Firefox or Safari on a computer or phone.</p>') +
          '<label class="ix-switch"><input type="checkbox" id="ix-say" checked><span>Read the questions aloud</span></label></div>';
      },
      function () {
        return '<div class="ix-speak">' + recBadge + '<span class="ix-tag">Part 1, 4 to 5 minutes</span><h2>Introduction and interview</h2><p class="ix-muted">Answer each question in 2 or 3 sentences: answer, reason, example.</p><h3>' + esc(p1.topic) + '</h3><ol class="ix-sq">' + p1.qs.map(function (q) { return "<li>" + esc(q) + "</li>"; }).join("") + '</ol><h3>' + esc(p1b.topic) + '</h3><ol class="ix-sq" start="5">' + p1b.qs.map(function (q) { return "<li>" + esc(q) + "</li>"; }).join("") + "</ol></div>";
      },
      function () {
        return '<div class="ix-speak">' + recBadge + '<span class="ix-tag">Part 2, 3 to 4 minutes</span><h2>Long turn</h2><div class="ix-cue"><b>' + esc(card.card) + '</b><p>You should say:</p><ul>' + card.points.map(function (p) { return "<li>" + esc(p) + "</li>"; }).join("") + '</ul></div><div class="ix-cd"><b id="ix-cd">1:00</b><span id="ix-cd-l">Preparation time. Make notes below. Recording starts when you start talking.</span></div><textarea class="ix-notes" placeholder="Notes: keywords only"></textarea><button type="button" class="ix-link-btn" id="ix-skip">I am ready, start talking</button></div>';
      },
      function () {
        return '<div class="ix-speak">' + recBadge + '<span class="ix-tag">Part 3, 4 to 5 minutes</span><h2>Discussion</h2><p class="ix-muted">Give an opinion, explain it, add an example, and consider another view. Aim for 45 to 60 seconds each.</p><ol class="ix-sq">' + card.p3.map(function (q) { return "<li>" + esc(q) + "</li>"; }).join("") + "</ol></div>";
      }
    ];
    var sayOn = true;
    var say = function (txts) { if (!sayOn) return; speakLines(txts.map(function (t) { return ["E", t]; }), { E: "f1" }); };
    function selfScoreSpeaking(notice) {
      $("#ix-qnav").hidden = true;
      body.innerHTML = '<div class="ix-result">' + (notice ? '<p class="ix-warn">' + esc(notice) + "</p>" : "") + "<h2>Speaking: self-score</h2>" + parts.map(function (p, i) { if (!p) return ""; var u = URL.createObjectURL(p.blob); urls.push(u); return "<p><b>" + PART_NAMES[i] + '</b></p><audio controls src="' + u + '"></audio>'; }).join("") +
        '<p class="ix-muted">Listen back if you recorded, then rate each criterion honestly. Your band is the average.</p>' + rubric("s", CRIT_S) + '<div class="ix-band-live"><span>Estimated Speaking band</span><b id="ix-sband">-</b><button type="button" class="btn ix-btn-main" id="ix-ssave" disabled>Save result</button></div></div>';
      var calc = function () { var v = CRIT_S.map(function (c) { return +($('[data-r="s' + c[0] + '"]', body).value || 0); }); var b = v.every(Boolean) ? roundBand(v.reduce(function (a, x) { return a + x; }, 0) / 4) : null; $("#ix-sband").textContent = b == null ? "-" : fmtBand(b); $("#ix-ssave").disabled = b == null; return b; };
      body.addEventListener("change", calc);
      $("#ix-ssave").onclick = function () { var b = calc(); if (b == null) return; addResult({ skill: "speaking", label: "Speaking (self-assessed)", band: b, raw: null, src: "self" }); this.textContent = "Saved"; this.disabled = true; };
      setSubmit("Close", closeRunner);
      body.scrollTop = 0;
    }
    function markWithAI() {
      var c = cloud(), have = parts.map(function (p, i) { return p ? i : -1; }).filter(function (i) { return i > -1; });
      if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
      if (!c || !have.length) return selfScoreSpeaking(have.length ? "" : "Nothing was recorded, so this attempt can only be self-scored.");
      $("#ix-qnav").hidden = true; $("#ix-submit").hidden = true;
      var texts = [], k = 0;
      var nextPart = function () {
        if (k >= have.length) return assess();
        var i = have[k], p = parts[i];
        body.innerHTML = aiLoading("Listening to your answers", "Turning " + PART_NAMES[i] + " into text (" + (k + 1) + " of " + have.length + ").");
        c.api("transcribe", { method: "POST", body: p.blob, headers: { "Content-Type": p.blob.type || "audio/webm" } }).then(function (j) {
          if (j._status === 401) { body.innerHTML = '<p class="ix-warn">Your session ended. Sign in again and we will mark your recording; nothing is lost.</p>'; c.reauth(nextPart); return; }
          if (!j.ok) throw new Error(j.error || "Transcription failed");
          texts[i] = j.text || ""; k++; nextPart();
        }).catch(function (e) { selfScoreSpeaking((e && e.message) || "We could not transcribe your recording."); });
      };
      var assess = function () {
        body.innerHTML = aiLoading("Marking your speaking", "The AI examiner is scoring fluency, vocabulary, grammar and pronunciation.");
        var payload = { parts: have.map(function (i) { return { name: PART_NAMES[i], seconds: Math.round(parts[i].seconds), questions: partQs[i], transcript: texts[i] }; }) };
        c.api("assess/speaking", { method: "POST", body: JSON.stringify(payload) }).then(function (j) {
          if (j._status === 401) { body.innerHTML = '<p class="ix-warn">Your session ended. Sign in again and we will mark your speaking; nothing is lost.</p>'; c.reauth(assess); return; }
          if (!j.ok) return selfScoreSpeaking(j.error || "AI marking is not available right now.");
          var rep = j.report;
          addResult({ skill: "speaking", label: "Speaking (AI marked)", band: rep.band, raw: null, rid: rep.id, src: "ai", crit: rep.crit });
          var au = have.map(function (i) { var u = URL.createObjectURL(parts[i].blob); urls.push(u); return u; });
          body.innerHTML = renderSpeakingReport(rep, au);
          body.scrollTop = 0;
          setSubmit("Close", closeRunner);
        }).catch(function () { selfScoreSpeaking("We could not reach the AI examiner. Check your connection."); });
      };
      nextPart();
    }
    var go = function () {
      if (cd) { clearInterval(cd); cd = null; }
      stopSpeech();
      if (step === 4) { stopPart().then(markWithAI); return; }
      body.innerHTML = steps[step]();
      body.scrollTop = 0;
      if (step === 1) { startPart(0); say(["Let's talk about " + p1.topic.toLowerCase() + ".", p1.qs[0]]); }
      if (step === 2) {
        stopPart();
        say(["Now I'm going to give you a topic, and I'd like you to talk about it for one to two minutes. You have one minute to think about what you're going to say. " + card.card]);
        var left = 60, phase = "prep";
        var tick = function () {
          left--; $("#ix-cd").textContent = Math.floor(left / 60) + ":" + ("0" + left % 60).slice(-2);
          if (left <= 0) {
            if (phase === "prep") { phase = "talk"; left = 120; startPart(1); $("#ix-skip").hidden = true; $("#ix-cd-l").textContent = "Speak now. Keep going until the timer ends."; $("#ix-cd").classList.add("talk"); say(["All right? Remember you have one to two minutes for this. Please start speaking now."]); }
            else { clearInterval(cd); cd = null; $("#ix-cd").textContent = "Time"; $("#ix-cd-l").textContent = "Thank you. Press Next for Part 3."; }
          }
        };
        cd = setInterval(tick, 1000);
        $("#ix-skip").onclick = function () { if (phase === "prep") { left = 1; tick(); } };
      }
      if (step === 3) { startPart(2); say(["We've been talking about " + card.card.toLowerCase().replace(/^describe /, "").replace(/\.$/, "") + ". I'd like to discuss some more general questions related to this.", card.p3[0]]); }
      setSubmit(step === 0 ? "Start" : step === 3 ? "Finish and get my score" : "Next", function () {
        if (step === 0) {
          sayOn = !$("#ix-say") || $("#ix-say").checked;
          if (canRec) {
            $("#ix-submit").disabled = true;
            navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }).then(function (s) {
              stream = s; $("#ix-submit").disabled = false; step = 1; go();
            }).catch(function () {
              $("#ix-submit").disabled = false;
              step = 1; go();
              body.insertAdjacentHTML("afterbegin", '<p class="ix-warn" role="alert">Microphone access was not allowed, so this attempt cannot be marked by AI. You can still practise and score yourself at the end. To allow it next time, click the lock icon next to the web address.</p>');
            });
            return;
          }
        }
        step++; go();
      });
    };
    go();
  }

  /* ---------- results ---------- */
  function showResult(title, band, raw, of, rows, extra, aiP) {
    $("#ix-qnav").hidden = true;
    var body = $("#ix-run-body");
    body.innerHTML = '<div class="ix-result"><h2>' + esc(title) + '</h2><div class="ix-score"><div><span>Estimated band</span><b>' + fmtBand(band) + '</b></div><div><span>Correct</span><b>' + raw + "/" + of + "</b></div></div>" + (aiP ? '<div id="ix-ai-obj"></div>' : "") + reviewTable(rows) + (extra || "") + "</div>";
    body.scrollTop = 0;
    if (aiP) mountObjective("ix-ai-obj", aiP);
    setSubmit("Close", closeRunner);
  }
  function reviewTable(rows) {
    var wrong = rows.filter(function (r) { return !r[3]; }).length;
    return '<h3>Review (' + wrong + ' to fix)</h3><div class="ix-review"><table><thead><tr><th>Q</th><th>Your answer</th><th>Correct answer</th><th></th></tr></thead><tbody>' + rows.map(function (r) {
      return '<tr class="' + (r[3] ? "ok" : "no") + '"><td>' + r[0] + "</td><td>" + esc(r[1] || "(blank)") + "</td><td>" + esc(r[2]) + '</td><td aria-label="' + (r[3] ? "correct" : "wrong") + '">' + (r[3] ? '<i class="ix-ok">&#10003;</i>' : '<i class="ix-no">&#10007;</i>') + "</td></tr>";
    }).join("") + "</tbody></table></div>";
  }
  function confirmSubmit(root, total) {
    var n = Object.keys(readAnswers(root)).length;
    return n >= total || confirm("You have answered " + n + " of " + total + " questions. Submit anyway? Blank answers score zero.");
  }
  function range(a, b) { var r = []; for (var i = a; i <= b; i++) r.push(i); return r; }

  /* ---------- AI marking: shared ---------- */
  var QTYPE = { gap: "note or form completion", gapbox: "summary completion from a word box", mcq: "multiple choice", tfng: "TRUE, FALSE, NOT GIVEN", match: "matching" };
  function qTypes(groups) {
    var t = {};
    groups.forEach(function (g) {
      if (g.answers) Object.keys(g.answers).forEach(function (n) { t[n] = g.type; });
      if (g.items) g.items.forEach(function (it) { t[it.n] = g.type; });
    });
    return t;
  }
  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 3) return 9;
    var d = []; for (var i = 0; i <= a.length; i++) d[i] = [i];
    for (var j = 0; j <= b.length; j++) d[0][j] = j;
    for (i = 1; i <= a.length; i++) for (j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[a.length][b.length];
  }
  function mistakeCat(given, answers, type) {
    if (!given) return "blank";
    if (type !== "gap") return "wrong choice";
    var g = norm(given), words = String(given).trim().split(/\s+/).length;
    var maxW = Math.max.apply(null, answers.map(function (a) { return String(a).split(/\s+/).length; }));
    for (var i = 0; i < answers.length; i++) {
      var a = norm(answers[i]);
      if (a && (g.replace(/e?s$/, "") === a.replace(/e?s$/, "") || g.replace(/(ed|ing)$/, "") === a.replace(/(ed|ing)$/, ""))) return "plural or word form";
      if (a.length > 3 && lev(g, a) <= 2) return "spelling slip";
      if (a && g.indexOf(a) > -1 && words > maxW) return "too many words";
    }
    return "wrong answer";
  }
  function wrongList(rows, types) {
    return rows.filter(function (r) { return !r[3]; }).map(function (r) {
      var all = r[4] || [r[2]];
      return { q: r[0], type: QTYPE[types[r[0]]] || "question", cat: mistakeCat(r[1], all, types[r[0]]), given: r[1] || "", correct: r[2] };
    });
  }
  function aiLoading(title, text) {
    return '<div class="ix-ai-wait" role="status"><span class="ix-spin" aria-hidden="true"></span><div><b>' + esc(title) + "</b><p>" + esc(text) + "</p></div></div>";
  }
  function list(items, cls) { return items && items.length ? '<ul class="' + (cls || "ix-ai-list") + '">' + items.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>" : ""; }
  function critBars(crit, names) {
    return '<div class="ix-crit">' + Object.keys(names).filter(function (k) { return crit[k] != null; }).map(function (k) {
      var v = crit[k];
      return '<div class="ix-crit-row"><span>' + esc(names[k]) + '</span><i><em style="width:' + (v / 9 * 100) + '%"></em></i><b>' + fmtBand(v) + "</b></div>";
    }).join("") + "</div>";
  }
  function corrections(c) {
    if (!c || !c.length) return "";
    return '<h4>Corrections from your answer</h4><div class="ix-corr">' + c.map(function (x) {
      return '<div><p class="ix-corr-o"><s>' + esc(x.original) + '</s></p><p class="ix-corr-b">' + esc(x.better) + "</p>" + (x.why ? "<small>" + esc(x.why) + "</small>" : "") + "</div>";
    }).join("") + "</div>";
  }
  var W_NAMES = { ta: "Task Achievement", tr: "Task Response", cc: "Coherence and Cohesion", lr: "Lexical Resource", gr: "Grammatical Range and Accuracy" };
  var S_NAMES = { fc: "Fluency and Coherence", lr: "Lexical Resource", gr: "Grammatical Range and Accuracy", pr: "Pronunciation (estimate)" };
  function aiNote() { return '<p class="ix-ai-note">Marked by AI against the public IELTS criteria. It is a strong guide, not an official score; real examiners may differ by about half a band.</p>'; }
  function renderWritingReport(rep, extras) {
    extras = extras || {};
    return '<div class="ix-result ix-ai-rep"><span class="ix-tag ix-tag-ai">AI marked</span><h2>Writing result</h2>' +
      '<div class="ix-score">' + rep.tasks.map(function (t) { return "<div><span>Task " + t.task + (t.task === 1 ? " letter" : " essay") + "</span><b>" + fmtBand(t.band) + "</b><small>" + t.words + " words</small></div>"; }).join("") +
      '<div class="ix-score-main"><span>Writing band</span><b>' + fmtBand(rep.band) + "</b><small>Task 2 counts double</small></div></div>" +
      rep.tasks.map(function (t) {
        var txt = rep.texts && rep.texts["t" + t.task];
        return '<section class="ix-ai-task"><h3>Task ' + t.task + ": " + (t.task === 1 ? "letter" : "essay") + "</h3>" + critBars(t.crit, W_NAMES) +
          (t.summary ? '<p class="ix-ai-sum">' + esc(t.summary) + "</p>" : "") +
          (t.strengths && t.strengths.length ? "<h4>What worked</h4>" + list(t.strengths, "ix-ai-list ok") : "") +
          (t.improvements && t.improvements.length ? "<h4>How to reach the next band</h4>" + list(t.improvements, "ix-ai-list up") : "") +
          corrections(t.corrections) +
          (extras["model" + t.task] || "") +
          (txt && txt.text ? '<details class="ix-model"><summary>Your ' + (t.task === 1 ? "letter" : "essay") + "</summary>" + (txt.prompt ? '<p class="ix-muted">' + esc(txt.prompt) + "</p>" : "") + "<pre>" + esc(txt.text) + "</pre></details>" : "") + "</section>";
      }).join("") + aiNote() + "</div>";
  }
  function renderSpeakingReport(rep, audio) {
    audio = audio || {};
    var st = rep.stats || {};
    return '<div class="ix-result ix-ai-rep"><span class="ix-tag ix-tag-ai">AI marked</span><h2>Speaking result</h2>' +
      '<div class="ix-score"><div class="ix-score-main"><span>Speaking band</span><b>' + fmtBand(rep.band) + "</b></div>" +
      "<div><span>Words spoken</span><b>" + (st.words || 0) + "</b></div><div><span>Words per minute</span><b>" + (st.wpm || "-") + "</b><small>Across the whole recording, including pauses</small></div><div><span>Filler words</span><b>" + (st.fillers || 0) + "</b><small>um, er, you know</small></div></div>" +
      critBars(rep.crit || {}, S_NAMES) +
      (rep.summary ? '<p class="ix-ai-sum">' + esc(rep.summary) + "</p>" : "") +
      (rep.strengths && rep.strengths.length ? "<h4>What worked</h4>" + list(rep.strengths, "ix-ai-list ok") : "") +
      (rep.improvements && rep.improvements.length ? "<h4>How to reach the next band</h4>" + list(rep.improvements, "ix-ai-list up") : "") +
      corrections(rep.corrections) +
      (rep.samples && rep.samples.length ? "<h4>Band 8 sample answers</h4>" + rep.samples.map(function (x) { return '<div class="ix-sample"><b>' + esc(x.question) + "</b><p>" + esc(x.answer) + "</p></div>"; }).join("") : "") +
      "<h4>What we heard</h4>" + (rep.parts || []).map(function (p, i) {
        return '<details class="ix-model"' + (i ? "" : " open") + "><summary>" + esc(p.name) + " (" + Math.round(p.seconds || 0) + " s)</summary>" + (audio[i] ? '<audio controls src="' + audio[i] + '"></audio>' : "") + '<p class="ix-transcript">' + esc(p.transcript || "(no speech detected)") + "</p></details>";
      }).join("") +
      '<p class="ix-ai-note">The transcript comes from speech recognition, so small errors are normal. Pronunciation is estimated from it and is the least certain score. Your audio is used only to make this transcript and is not stored.</p></div>';
  }
  function renderObjective(rep) {
    if (!rep) return "";
    var cats = rep.cats || {};
    var chips = Object.keys(cats).sort(function (a, b) { return cats[b] - cats[a]; }).map(function (k) { return '<span class="ix-cat">' + esc(k) + " <b>" + cats[k] + "</b></span>"; }).join("");
    return '<div class="ix-ai-box"><span class="ix-tag ix-tag-ai">AI insights</span>' + (rep.summary ? '<p class="ix-ai-sum">' + esc(rep.summary) + "</p>" : "") +
      (chips ? '<div class="ix-cats">' + chips + "</div>" : "") +
      (rep.patterns && rep.patterns.length ? '<div class="ix-pats">' + rep.patterns.map(function (p) { return "<div><b>" + esc(p.title) + "</b><p>" + esc(p.detail) + "</p></div>"; }).join("") + "</div>" : "") +
      (rep.actions && rep.actions.length ? "<h4>Practise this week</h4>" + list(rep.actions, "ix-ai-list up") : "") + "</div>";
  }
  function renderReport(rep) {
    if (!rep) return "";
    if (rep.skill === "writing") return renderWritingReport(rep);
    if (rep.skill === "speaking") return renderSpeakingReport(rep);
    return '<div class="ix-result"><h2>' + (rep.skill === "reading" ? "Reading" : "Listening") + ' result</h2><div class="ix-score"><div><span>Band</span><b>' + fmtBand(rep.band) + "</b></div><div><span>Correct</span><b>" + rep.raw + "/40</b></div></div>" + renderObjective(rep) +
      (rep.wrong && rep.wrong.length ? '<h3>Questions to review</h3><div class="ix-review"><table><thead><tr><th>Q</th><th>Type</th><th>Your answer</th><th>Correct</th></tr></thead><tbody>' + rep.wrong.map(function (w) { return '<tr class="no"><td>' + w.q + "</td><td>" + esc(w.type) + "</td><td>" + esc(w.given || "(blank)") + "</td><td>" + esc(w.correct) + "</td></tr>"; }).join("") + "</tbody></table></div>" : "") + "</div>";
  }
  // Ask for AI insights on a Listening or Reading attempt; the report id is attached to the saved result.
  function objectiveAI(skill, r, rows, types) {
    var c = cloud(); if (!c) return Promise.resolve(null);
    var wrong = wrongList(rows, types);
    return c.api("assess/objective", { method: "POST", body: JSON.stringify({ skill: skill, raw: r.raw, band: r.band, wrong: wrong }) }).then(function (j) {
      if (j._status === 401) return { error: "Your session ended, so AI insights were skipped. Your score is saved in this browser and syncs when you sign in again." };
      if (!j.ok) return { error: j.error || "AI insights are not available right now." };
      r.rid = j.report.id; r.src = r.src || "auto"; save(); renderDash();
      return j.report;
    }).catch(function () { return { error: "AI insights are not available right now." }; });
  }
  function mountObjective(id, promise) {
    var el = document.getElementById(id); if (!el || !promise) return;
    el.innerHTML = aiLoading("Reading your mistakes", "The AI tutor is looking for patterns in the questions you missed.");
    promise.then(function (rep) {
      var m = document.getElementById(id); if (!m) return;
      m.innerHTML = !rep ? "" : rep.error ? '<p class="ix-muted">' + esc(rep.error) + "</p>" : renderObjective(rep);
    });
  }
  function openReport(rid) {
    var c = cloud(); if (!c) return;
    openRunner("Feedback report"); $("#ix-qnav").hidden = true;
    var body = $("#ix-run-body");
    body.innerHTML = aiLoading("Loading your report", "Fetching the saved feedback from your account.");
    setSubmit("Close", closeRunner);
    c.api("report/" + rid).then(function (j) {
      if (j._status === 401) { closeRunner(); c.reauth(function () { openReport(rid); }); return; }
      body.innerHTML = j.ok ? renderReport(j.report) : '<p class="ix-muted">This report could not be loaded.</p>';
    }).catch(function () { body.innerHTML = '<p class="ix-muted">This report could not be loaded. Check your connection.</p>'; });
  }

  /* ---------- AI coach and progress chart ---------- */
  var coach = { data: null, loaded: false, busy: false, err: "" };
  function loadCoach() {
    var c = cloud(); if (!c || coach.loaded) return;
    coach.loaded = true;
    c.api("coach").then(function (j) { if (j.ok) { coach.data = j.coach; renderCoach(); } });
  }
  function refreshCoach() {
    var c = cloud(); if (!c || coach.busy) return;
    coach.busy = true; coach.err = ""; renderCoach();
    var go = function () {
      c.api("coach", { method: "POST", body: "{}" }).then(function (j) {
        coach.busy = false;
        if (j._status === 401) { renderCoach(); c.reauth(refreshCoach); return; }
        if (j.ok) coach.data = j.coach; else coach.err = j.error || "The coach is not available right now.";
        renderCoach();
      }).catch(function () { coach.busy = false; coach.err = "The coach is not available right now."; renderCoach(); });
    };
    setTimeout(go, 1300); // let any pending progress save land first
  }
  function renderCoach() {
    var el = $("#ix-coach"); if (!el) return;
    var m = load(), n = m.results.length, d = coach.data;
    var head = '<div class="ix-coach-h"><span class="ix-tag ix-tag-ai">AI coach</span>' + (n ? '<button type="button" class="btn ix-btn-ghost" id="ix-coach-go"' + (coach.busy ? " disabled" : "") + ">" + (coach.busy ? "Reading your history..." : d ? "Refresh insights" : "Get my insights") + "</button>" : "") + "</div>";
    if (!n) { el.innerHTML = head + '<p class="ix-muted">Take any test and the coach will read your scores and feedback, then tell you where you stand and what to do next.</p>'; return; }
    if (coach.err) { el.innerHTML = head + '<p class="ix-muted">' + esc(coach.err) + "</p>"; return; }
    if (!d) { el.innerHTML = head + '<p class="ix-muted">' + (coach.busy ? "Reading your history..." : "Get a summary of your strengths, weakest criteria and a 7 day plan, based on all " + n + " attempt" + (n > 1 ? "s" : "") + ".") + "</p>"; return; }
    var stale = n > (d.basedOn || 0);
    var ready = String(d.readiness || ""), cls = /^ready/i.test(ready) ? "ok" : /close/i.test(ready) ? "mid" : "low";
    el.innerHTML = head + '<p class="ix-coach-head">' + esc(d.headline) + "</p>" + (ready ? '<p class="ix-ready ' + cls + '">' + esc(ready) + "</p>" : "") +
      '<div class="ix-coach-cols"><div><h4>Strengths</h4>' + list(d.strengths, "ix-ai-list ok") + "</div><div><h4>Focus on</h4>" + list(d.focus, "ix-ai-list up") + "</div><div><h4>Next 7 days</h4>" + list(d.plan, "ix-ai-list") + "</div></div>" +
      '<p class="ix-muted ix-coach-date">Based on ' + (d.basedOn || n) + " attempt" + ((d.basedOn || n) > 1 ? "s" : "") + ", " + new Date(d.date).toLocaleDateString() + (stale ? ". You have new results; refresh for an updated view." : ".") + "</p>";
  }
  var chartW = 0;
  window.addEventListener("resize", function () { var el = $("#ix-chart"); if (!el || !el.clientWidth || Math.abs(el.clientWidth - chartW) < 30) return; chartW = el.clientWidth; renderChart(); });
  var SERIES = [["listening", "Listening"], ["reading", "Reading"], ["writing", "Writing"], ["speaking", "Speaking"]];
  function renderChart() {
    var el = $("#ix-chart"), lg = $("#ix-legend"); if (!el) return;
    var m = load(), res = m.results.slice().sort(function (a, b) { return a.date - b.date; });
    if (res.length < 2) { el.innerHTML = '<p class="ix-muted ix-chart-empty">Your band for each skill will be plotted here after two or more attempts.</p>'; if (lg) lg.innerHTML = ""; return; }
    var W = Math.max(300, Math.round(el.clientWidth || 640)), H = W < 500 ? 200 : 240, L = 30, R = 12, T = 14, B = 26;
    var bands = res.map(function (r) { return r.band; }).concat(m.target ? [m.target] : []);
    var lo = Math.max(0, Math.floor(Math.min.apply(null, bands)) - 1), hi = 9;
    var x = function (i) { return L + (res.length === 1 ? 0 : i * (W - L - R) / (res.length - 1)); };
    var y = function (b) { return T + (hi - b) * (H - T - B) / (hi - lo); };
    var g = "";
    for (var b = lo; b <= hi; b++) g += '<line class="ix-grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(b) + '" y2="' + y(b) + '"/><text class="ix-ax" x="' + (L - 8) + '" y="' + (y(b) + 4) + '" text-anchor="end">' + b + "</text>";
    if (m.target) g += '<line class="ix-target-line" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(m.target) + '" y2="' + y(m.target) + '"/><text class="ix-ax ix-target-t" x="' + (W - R) + '" y="' + (y(m.target) - 5) + '" text-anchor="end">Target ' + fmtBand(m.target) + "</text>";
    var first = new Date(res[0].date).toLocaleDateString(undefined, { day: "numeric", month: "short" }), last = new Date(res[res.length - 1].date).toLocaleDateString(undefined, { day: "numeric", month: "short" });
    g += '<text class="ix-ax" x="' + L + '" y="' + (H - 6) + '">' + first + '</text><text class="ix-ax" x="' + (W - R) + '" y="' + (H - 6) + '" text-anchor="end">' + last + "</text>";
    var used = [];
    SERIES.forEach(function (sk, si) {
      var pts = []; res.forEach(function (r, i) { if (r.skill === sk[0]) pts.push([x(i), y(r.band), r]); });
      if (!pts.length) return; used.push(si);
      if (pts.length > 1) g += '<polyline class="ix-line s' + si + '" points="' + pts.map(function (p) { return p[0] + "," + p[1]; }).join(" ") + '"/>';
      pts.forEach(function (p) {
        var lab = sk[1] + ": band " + fmtBand(p[2].band) + (p[2].raw != null ? " (" + p[2].raw + "/40)" : "") + ", " + new Date(p[2].date).toLocaleDateString();
        g += '<g class="ix-pt" tabindex="0" aria-label="' + esc(lab) + '" data-tip="' + esc(lab) + '"><circle class="ix-hit" cx="' + p[0] + '" cy="' + p[1] + '" r="12"/><circle class="ix-dot s' + si + '" cx="' + p[0] + '" cy="' + p[1] + '" r="4.5"/></g>';
      });
    });
    el.innerHTML = '<svg width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Band scores over time for each skill; the full list is in All attempts below">' + g + '</svg><div class="ix-tip" hidden></div>';
    if (lg) lg.innerHTML = used.map(function (si) { return '<span><i class="s' + si + '"></i>' + SERIES[si][1] + "</span>"; }).join("");
    var show = function (pt) {
      var tip = $(".ix-tip", el), svg = $("svg", el); if (!tip || !svg) return;
      if (!pt) { tip.hidden = true; return; }
      var c = pt.querySelector(".ix-dot"), r = svg.getBoundingClientRect(), sc = r.width / W;
      tip.textContent = pt.getAttribute("data-tip"); tip.hidden = false;
      var left = +c.getAttribute("cx") * sc, top = +c.getAttribute("cy") * sc;
      tip.style.left = Math.min(Math.max(left, 90), r.width - 90) + "px"; tip.style.top = top + "px";
    };
    el.onmouseover = function (e) { show(e.target.closest(".ix-pt")); };
    el.onmouseleave = function () { show(null); };
    if (!el._ixFocus) {
      el._ixFocus = true;
      el.addEventListener("focusin", function (e) { el._ixShow && el._ixShow(e.target.closest(".ix-pt")); });
      el.addEventListener("focusout", function () { el._ixShow && el._ixShow(null); });
    }
    el._ixShow = show;
  }

  /* ---------- full test flow ---------- */
  function fullTest() {
    var out = [];
    var interstitial = function (title, text, btn, fn) {
      stopTimer(); $("#ix-qnav").hidden = true;
      $("#ix-run-body").innerHTML = '<div class="ix-speak ix-inter"><span class="ix-tag">Full mock test</span><h2>' + esc(title) + "</h2><p>" + text + "</p></div>";
      setSubmit(btn, fn);
    };
    track("ielts_full_start");
    openRunner("Full mock test"); run.flow = "full";
    interstitial("Mock Test 1: Listening, Reading and Writing", "You will take the three sections back to back, with no breaks, as on test day: Listening (30 minutes), Reading (60 minutes) and Writing (60 minutes). Find a quiet place, use headphones for Listening, and keep a glass of water nearby.", "Start Listening", function () {
      listening(function (r1) {
        out.push(r1);
        interstitial("Listening done", "Your Listening answers are saved. Next is Reading: 60 minutes, 3 sections, 40 questions.", "Start Reading", function () {
          reading(function (r2) {
            out.push(r2);
            interstitial("Reading done", "Last section: Writing, 60 minutes for a letter and an essay.", "Start Writing", function () {
              writing(function (r3) {
                out.push(r3);
                var bands = out.map(function (x) { return x.band; });
                $("#ix-run-body").innerHTML = '<div class="ix-result"><h2>Full mock test result</h2><div class="ix-score">' + out.map(function (x) { return "<div><span>" + x.skill.charAt(0).toUpperCase() + x.skill.slice(1) + "</span><b>" + fmtBand(x.band) + "</b>" + (x.raw != null ? "<small>" + x.raw + "/40</small>" : "") + "</div>"; }).join("") + '<div class="ix-score-main"><span>Average of 3</span><b>' + fmtBand(roundBand(bands.reduce(function (a, b) { return a + b; }, 0) / 3)) + '</b></div></div><p class="ix-muted">Take the Speaking test separately to complete your overall estimate on the dashboard.</p><h3>Listening review</h3><div id="ix-ai-fl"></div>' + reviewTable(out[0].rows).replace(/<h3>.*?<\/h3>/, "") + (out[0].extra || "") + '<h3>Reading review</h3><div id="ix-ai-fr"></div>' + reviewTable(out[1].rows).replace(/<h3>.*?<\/h3>/, "") + '<p class="ix-muted">Your Writing feedback is saved: open it any time from All attempts on your dashboard.</p><button type="button" class="btn ix-btn-main" data-ix-start="speaking">Take the Speaking test</button></div>';
                $("#ix-run-body").scrollTop = 0; $("#ix-qnav").hidden = true;
                mountObjective("ix-ai-fl", out[0].ai); mountObjective("ix-ai-fr", out[1].ai);
                setSubmit("Close", closeRunner);
              });
            });
          });
        });
      });
    });
  }

  /* ---------- drills ---------- */
  function drill(name) {
    var d = D.drills[name]; if (!d) return;
    openRunner(d.title);
    var body = $("#ix-run-body"), h = '<div class="ix-drill"><p class="ix-muted">' + esc(d.intro) + "</p><ol>";
    d.items.forEach(function (it, i) {
      var n = i + 1;
      if (name === "dictation") h += '<li class="ix-q" id="ixq-' + n + '"><button type="button" class="ix-play" data-say="' + i + '">Play</button><input type="text" data-q="' + n + '" autocomplete="off" spellcheck="false" aria-label="Item ' + n + '"></li>';
      else if (name === "tfng") h += '<li class="ix-q ix-tf" id="ixq-' + n + '"><blockquote>' + esc(it.text) + "</blockquote><p><b>" + esc(it.q) + "</b></p>" + ["TRUE", "FALSE", "NOT GIVEN"].map(function (o) { return '<label><input type="radio" name="d' + n + '" value="' + o + '" data-q="' + n + '"><span>' + o + "</span></label>"; }).join("") + "</li>";
      else if (name === "tone") h += '<li class="ix-q ix-tf" id="ixq-' + n + '"><p><b>' + esc(it.q) + "</b></p>" + ["Formal", "Semi-formal", "Informal"].map(function (o) { return '<label><input type="radio" name="d' + n + '" value="' + o + '" data-q="' + n + '"><span>' + o + "</span></label>"; }).join("") + "</li>";
      else h += '<li class="ix-q ix-tf" id="ixq-' + n + '"><p><b>' + esc(it.q) + "</b></p>" + it.opts.map(function (o) { return '<label><input type="radio" name="d' + n + '" value="' + o + '" data-q="' + n + '"><span>' + esc(o) + "</span></label>"; }).join("") + "</li>";
    });
    body.innerHTML = h + "</ol></div>";
    if (name === "dictation" && !synth) body.insertAdjacentHTML("afterbegin", '<p class="ix-warn">Your browser cannot play audio. Try Chrome, Edge or Safari.</p>');
    body.addEventListener("click", function (e) {
      var b = e.target.closest("[data-say]"); if (!b) return;
      speakLines([["E", d.items[+b.getAttribute("data-say")].say]], { E: "f1" });
    });
    setSubmit("Check answers", function () {
      stopSpeech();
      var a = readAnswers(body), ok = 0, rows = [];
      d.items.forEach(function (it, i) {
        var n = i + 1, ans = Array.isArray(it.ans) ? it.ans : [it.ans], r = isRight(a[n], ans);
        if (r) ok++; rows.push([n, a[n] || "", ans[0], r]);
      });
      var pct = Math.round(ok / d.items.length * 100), m = load();
      m.drills[name] = Math.max(m.drills[name] || 0, pct); tickPending("D:" + name); save(); renderDash(); renderTracks();
      track("ielts_drill", { drill: name, pct: pct });
      body.innerHTML = '<div class="ix-result"><h2>' + esc(d.title) + '</h2><div class="ix-score"><div><span>Score</span><b>' + ok + "/" + d.items.length + "</b></div><div><span>Best</span><b>" + m.drills[name] + "%</b></div></div>" + reviewTable(rows) + "</div>";
      body.scrollTop = 0;
      setSubmit("Close", closeRunner);
    });
  }

  /* ---------- wiring ---------- */
  function openLesson(id) {
    var d = $('.ix-lesson[data-lesson="' + id + '"]'); if (!d) return;
    d.open = true; d.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  document.addEventListener("click", function (e) {
    var rp = e.target.closest("[data-report]");
    if (rp) { openReport(rp.getAttribute("data-report")); return; }
    if (e.target.closest("#ix-coach-go")) { refreshCoach(); return; }
    var tb = e.target.closest("button[data-track]");
    if (tb && D.tracks[tb.getAttribute("data-track")]) { var tk = tb.getAttribute("data-track"); guard(function () { setTrack(tk); var sec = $("#tracks"); if (sec) sec.scrollIntoView({ behavior: "smooth", block: "start" }); }); return; }
    if (e.target.closest("[data-track-switch]")) { var o = $(".ix-track-other"); if (o) o.hidden = !o.hidden; return; }
    if (e.target.closest("[data-track-restart]")) {
      var mm = load(), tr = mm.track; if (!tr || !confirm("Restart the " + D.tracks[tr].name + "? Your ticks for this track are cleared; lessons and scores stay.")) return;
      Object.keys(mm.plan).forEach(function (k) { if (k.indexOf(tr + ":") === 0) delete mm.plan[k]; });
      mm.trackStart[tr] = Date.now(); save(); renderTracks(); renderDash(); return;
    }
    var ab = e.target.closest("[data-act]");
    if (ab) {
      var act = ab.getAttribute("data-act"), kind = act.slice(0, 1), val = act.slice(2);
      if (kind === "L") { openLesson(val); return; }
      var taskKeyAttr = ab.getAttribute("data-task");
      guard(function () {
        if (!$("#ix-run").hidden) closeRunner();
        if (kind === "D") { drill(val); run.task = taskKeyAttr; return; }
        if (kind === "T") {
          if (val === "full") fullTest(); else if (val === "listening") listening(); else if (val === "reading") reading();
          else if (val === "writing") writing(null, { t1: pick(D.writing.task1), t2: pick(D.writing.task2) }); else if (val === "speaking") speaking();
          run.task = taskKeyAttr;
        }
      });
      return;
    }
    var s = e.target.closest("[data-ix-start]");
    if (s) {
      e.preventDefault();
      var k = s.getAttribute("data-ix-start");
      guard(function () {
        if (!$("#ix-run").hidden) closeRunner();
        track("ielts_start", { test: k });
        if (k === "full") fullTest(); else if (k === "listening") listening(); else if (k === "reading") reading();
        else if (k === "writing") writing(null, { t1: pick(D.writing.task1), t2: pick(D.writing.task2) }); else if (k === "speaking") speaking();
      });
      return;
    }
    var d = e.target.closest("[data-ix-drill]"); if (d) { var dname = d.getAttribute("data-ix-drill"); guard(function () { drill(dname); }); return; }
    var dn = e.target.closest(".ix-done");
    if (dn) { var id = dn.getAttribute("data-done"); guard(function () { var m = load(); m.lessons[id] = !m.lessons[id]; save(); renderDash(); renderTracks(); if (m.lessons[id]) track("ielts_lesson_done", { lesson: id }); }); return; }
    var g = e.target.closest("[data-goto]");
    if (g) { var q = $('[data-q="' + g.getAttribute("data-goto") + '"]', $("#ix-run-body")); if (q) { var box = q.closest(".ix-q, .ix-gap") || q; setTimeout(function () { box.scrollIntoView({ behavior: "smooth", block: "center" }); q.focus({ preventScroll: true }); }, 30); } }
  });
  document.addEventListener("change", function (e) {
    var tg = e.target.closest("#ix-target");
    if (tg) { var mt = load(); mt.target = tg.value ? +tg.value : null; save(); renderDash(); track("ielts_target", { band: mt.target }); return; }
    var p = e.target.closest("[data-tick]"); if (!p) return;
    if (!cloud()) { p.checked = !p.checked; guard(function () {}); return; }
    var key = p.getAttribute("data-tick"), parts = key.split(":"), m = load();
    var act = D.tracks[parts[0]].plan[+parts[1]][+parts[2]][1];
    if (act.indexOf("L:") === 0) m.lessons[act.slice(2)] = p.checked;
    if (p.checked) m.plan[key] = true; else delete m.plan[key];
    save(); renderDash(); renderTracks();
  });
  $("#ix-exit").addEventListener("click", function () {
    if (run.timer && !confirm("Exit the test? Your answers in this section will be lost.")) return;
    closeRunner();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !$("#ix-run").hidden && !run.timer) closeRunner(); });
  $("#ix-reset") && $("#ix-reset").addEventListener("click", function () {
    if (!confirm("Reset your scores, lessons and track ticks? Saved AI feedback reports stay in your account until you delete your data.")) return;
    mem = { lessons: {}, plan: {}, results: [], drills: {}, track: null, trackStart: {} }; save(); renderTracks(); renderDash();
  });
  window.addEventListener("beforeunload", function (e) { if (run.timer) { e.preventDefault(); e.returnValue = ""; } });
  window.IX_APP = { load: load, setMem: function (m) { mem = m; load(); try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) {} renderTracks(); renderDash(); } };
  document.addEventListener("ix-auth", function (e) {
    var u = e.detail;
    if (u) loadCoach(); else { coach = { data: null, loaded: false, busy: false, err: "" }; if (!$("#ix-run").hidden) closeRunner(); }
    renderDash();
  });
  renderTracks(); renderDash(); voices();
})();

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
    if (typeof gtag === "function") try { gtag("event", "ielts_video", { video: id }); } catch (x) {}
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
