/*
 * Created by: Claude (for Syed Hadi)
 * Date: 2026-12-14
 * Purpose: /canada-calculator. Monthly living costs for two adults and one child in Toronto, Montreal and
 *          Vancouver. Defaults come from window.CC_DATA (written by build/canada_calculator_page.py). The family
 *          options rebuild the defaults; any amount the reader types stays as their own until they reset.
 *          Choices and edits are kept in localStorage on this device only. Canada Child Benefit estimate uses the
 *          July 2026 to June 2027 CRA amounts for one child.
 * Owner: Syed Hadi (syedcreates.com)
 */
(function () {
  "use strict";
  var D = window.CC_DATA, root = document.getElementById("calculator");
  if (!D || !root) return;
  var KEY = "sc-canada-calc-v1";
  var CITIES = ["toronto", "montreal", "vancouver"];
  var NAMES = { toronto: "Toronto", montreal: "Montreal", vancouver: "Vancouver" };
  var KEYS = ["rent", "power", "internet", "phones", "tenant", "groceries", "childcare", "transit", "car", "eating_out", "household", "kid_extras"];
  var inputs = [].slice.call(root.querySelectorAll("#cc-table input[data-key]"));
  var state = { beds: "2", age: "u6", care: "1", move: "transit", style: "typical", income: "", edits: {} };

  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }
  function money(n) { return "$" + Math.round(n).toLocaleString("en-CA"); }
  function load() { try { var j = JSON.parse(localStorage.getItem(KEY) || "null"); if (j && j.edits) state = Object.assign(state, j); } catch (e) {} }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

  function defaults(city) {
    var L = D.lifestyle[state.style] || D.lifestyle.typical, transitOnly = state.move === "transit";
    return {
      rent: D.rent[state.beds][city], power: D.power[city], internet: D.internet[city], phones: D.phones[city], tenant: D.tenant[city],
      groceries: Math.round(D.groceries * L.groceries),
      childcare: state.care === "1" && state.age === "u6" ? Math.round(D.daycare_day[city] * D.care_days) : 0,
      transit: Math.round(((transitOnly ? 2 : 1) * D.adult_pass[city] + (state.age === "teen" ? D.teen_pass[city] : 0)) * 100) / 100,
      car: transitOnly ? 0 : D.car_ins[city] + D.car_run,
      eating_out: Math.round(D.eating_out * L.eating_out),
      household: Math.round(D.household * L.household),
      kid_extras: Math.round(D.kid_extras * L.kid_extras)
    };
  }
  function ccb() { // one child, CRA 2026-27
    var inc = parseFloat(state.income);
    if (!(inc >= 0) || state.income === "") return null;
    var c = D.ccb, max = state.age === "u6" ? c.under6 : c.six17, red = 0;
    if (inc > c.t2) red = (c.t2 - c.t1) * c.r1 + (inc - c.t2) * c.r2;
    else if (inc > c.t1) red = (inc - c.t1) * c.r1;
    return Math.max(0, max - red) / 12;
  }
  function value(city, key, def) { var e = state.edits[city + "." + key]; return e === undefined ? def[key] : e; }

  function render() {
    var totals = {}, defs = {};
    CITIES.forEach(function (c) { defs[c] = defaults(c); totals[c] = 0; KEYS.forEach(function (k) { totals[c] += value(c, k, defs[c]) || 0; }); });
    inputs.forEach(function (el) {
      var c = el.getAttribute("data-city"), k = el.getAttribute("data-key"), v = value(c, k, defs[c]), edited = state.edits[c + "." + k] !== undefined;
      if (document.activeElement !== el) el.value = Math.round(v);
      el.closest("td").classList.toggle("cc-edited", edited);
      el.closest("td").classList.toggle("cc-zero", !v);
    });
    var max = Math.max.apply(null, CITIES.map(function (c) { return totals[c]; })), min = Math.min.apply(null, CITIES.map(function (c) { return totals[c]; }));
    var benefit = ccb();
    CITIES.forEach(function (c) {
      var card = root.querySelector('.cc-card[data-city="' + c + '"]');
      card.querySelector(".cc-total").textContent = money(totals[c]);
      card.querySelector(".cc-bar i").style.width = (max ? 100 * totals[c] / max : 0).toFixed(1) + "%";
      card.querySelector(".cc-year").textContent = money(totals[c] * 12) + " a year";
      card.querySelector(".cc-net").textContent = benefit !== null ? money(totals[c] - benefit) + " after the child benefit" : "";
      card.classList.toggle("cc-low", totals[c] === min && max !== min);
      root.querySelector('[data-sum="' + c + '"]').textContent = money(totals[c]);
      root.querySelector('[data-ccb="' + c + '"]').textContent = benefit !== null ? "-" + money(benefit) : "Add income";
      root.querySelector('[data-after="' + c + '"]').textContent = benefit !== null ? money(totals[c] - benefit) : "-";
      root.querySelector('[data-rule="' + c + '"]').textContent = money(value(c, "rent", defs[c]) * 12 / 0.3);
    });
    [].forEach.call(root.querySelectorAll('input[type="radio"]'), function (r) { r.checked = state[r.name] === r.value; });
    var care = root.querySelector('input[name="care"][value="1"]');
    care.disabled = state.age !== "u6"; care.closest(".cc-pill").title = state.age !== "u6" ? "Daycare applies to children under 6" : "";
    var inc = document.getElementById("cc-income"); if (document.activeElement !== inc) inc.value = state.income;
    var hint = root.querySelector('tr[data-row="childcare"] th small');
    hint.textContent = state.age === "u6" ? "Licensed daycare, child under 6" : "Before and after school care, add your own";
    var thint = root.querySelector('tr[data-row="transit"] th small');
    thint.textContent = (state.move === "transit" ? "Two adult passes" : "One adult pass") + (state.age === "teen" ? " and a teen pass" : ", child rides free");
    window.__cc = { totals: totals, benefit: benefit };
    try { document.dispatchEvent(new CustomEvent("cc:update")); } catch (e) {}
  }

  var savedT;
  function changed() {
    save(); render();
    var s = document.getElementById("cc-saved"); s.classList.add("on"); clearTimeout(savedT); savedT = setTimeout(function () { s.classList.remove("on"); }, 1500);
  }
  root.addEventListener("change", function (e) {
    var t = e.target;
    if (t.type === "radio") {
      state[t.name] = t.value;
      // a new family option rebuilds the lines it drives, so old typed values there do not hide the change
      var drives = { beds: ["rent"], age: ["childcare", "transit"], care: ["childcare"], move: ["transit", "car"], style: ["groceries", "eating_out", "household", "kid_extras"] }[t.name] || [];
      Object.keys(state.edits).forEach(function (k) { if (drives.indexOf(k.split(".")[1]) >= 0) delete state.edits[k]; });
      changed(); track("cc_option", { name: t.name, value: t.value });
    }
  });
  root.addEventListener("input", function (e) {
    var t = e.target;
    if (t.id === "cc-income") { state.income = t.value.replace(/[^\d.]/g, ""); changed(); return; }
    if (t.matches("#cc-table input")) {
      var k = t.getAttribute("data-city") + "." + t.getAttribute("data-key"), v = parseFloat(t.value);
      if (t.value === "" || isNaN(v)) state.edits[k] = 0; else state.edits[k] = Math.max(0, v);
      changed();
    }
  });
  root.addEventListener("focusin", function (e) { if (e.target.matches("#cc-table input")) e.target.select(); });
  root.addEventListener("focusout", function (e) { if (e.target.matches("#cc-table input, #cc-income")) render(); });
  document.getElementById("cc-reset").addEventListener("click", function () {
    state = { beds: "2", age: "u6", care: "1", move: "transit", style: "typical", income: "", edits: {} };
    changed(); track("cc_reset");
  });
  document.getElementById("cc-copy").addEventListener("click", function () {
    var r = window.__cc, b = this;
    var lines = ["Monthly living costs, two adults and one child (syedcreates.com/canada-calculator):"];
    CITIES.forEach(function (c) { lines.push(NAMES[c] + ": " + money(r.totals[c]) + " a month" + (r.benefit !== null ? ", " + money(r.totals[c] - r.benefit) + " after the Canada Child Benefit" : "")); });
    var txt = lines.join("\n");
    (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(function () {
      b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy summary"; }, 1800);
    }).catch(function () { window.prompt("Copy this summary", txt); });
    track("cc_copy");
  });

  load(); render();
})();

/* ---------- part-time and odd jobs earnings (added 2026-12-14) ---------- */
(function () {
  "use strict";
  var D = window.CC_DATA, app = document.getElementById("cc-jobapp");
  if (!D || !D.jobs || !app) return;
  var KEY = "sc-canada-jobs-v1", CITIES = ["toronto", "montreal", "vancouver"];
  var list = document.getElementById("cc-jobs-list"), tpl = document.getElementById("cc-job-tpl");
  var st = { jobs: [{ job: "cashier", hrs: 20 }], ded: 15, student: false };
  try { var j = JSON.parse(localStorage.getItem(KEY) || "null"); if (j && Array.isArray(j.jobs) && j.jobs.length) st = Object.assign(st, j); } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  function money(n) { return "$" + Math.round(n).toLocaleString("en-CA"); }
  function track(n, p) { try { if (window.shTrack) window.shTrack(n, p || {}); } catch (e) {} }

  function draw() {
    list.innerHTML = "";
    st.jobs.forEach(function (r, i) {
      var n = tpl.content.firstElementChild.cloneNode(true);
      n.dataset.i = i;
      n.querySelector(".cc-jsel").value = D.jobs[r.job] ? r.job : "cashier";
      n.querySelector(".cc-jhrs").value = r.hrs;
      n.querySelector(".cc-jdel").hidden = st.jobs.length < 2;
      list.appendChild(n);
    });
    document.getElementById("cc-jadd").hidden = st.jobs.length >= 4;
    document.getElementById("cc-jded").value = st.ded;
    document.getElementById("cc-jstudent").checked = !!st.student;
    calc();
  }
  function calc() {
    var hrs = st.jobs.reduce(function (a, r) { return a + (+r.hrs || 0); }, 0);
    var totals = (window.__cc && window.__cc.totals) || {};
    var gross = {}, max = 0;
    CITIES.forEach(function (c) {
      gross[c] = st.jobs.reduce(function (a, r) { var job = D.jobs[r.job]; return a + (job ? job.pay[c] : 0) * (+r.hrs || 0) * D.weeks_per_month; }, 0);
      max = Math.max(max, gross[c]);
    });
    CITIES.forEach(function (c) {
      var card = app.querySelector('[data-jcity="' + c + '"]'), net = gross[c] * (1 - (Math.min(50, Math.max(0, +st.ded || 0)) / 100));
      card.querySelector(".cc-jtotal").textContent = money(gross[c]);
      card.querySelector(".cc-bar i").style.width = (max ? 100 * gross[c] / max : 0).toFixed(1) + "%";
      card.querySelector(".cc-jnet").textContent = "About " + money(net) + " after deductions";
      var t = totals[c];
      card.querySelector(".cc-jcover").textContent = t ? "Covers " + Math.round(100 * net / t) + "% of your " + money(t) + " monthly costs" : "";
      card.classList.toggle("cc-best", gross[c] === max && max > 0 && CITIES.some(function (o) { return gross[o] !== max; }));
    });
    var w = document.getElementById("cc-jwarn");
    if (st.student && hrs > 24) { w.hidden = false; w.textContent = hrs + " hours a week is over the 24 hour off-campus limit for international students during term. Full time is allowed only in scheduled breaks, and on-campus hours have no cap."; }
    else if (hrs > 60) { w.hidden = false; w.textContent = hrs + " hours a week is a lot on top of family life. Check the numbers still make sense."; }
    else w.hidden = true;
  }
  function onEdit(e) {
    var t = e.target, row = t.closest(".cc-job");
    if (row) {
      var r = st.jobs[+row.dataset.i];
      if (t.classList.contains("cc-jhrs")) r.hrs = Math.max(0, Math.min(80, parseFloat(t.value) || 0));
      if (t.classList.contains("cc-jsel") && r.job !== t.value) { r.job = t.value; track("cc_job", { job: t.value }); }
    } else if (t.id === "cc-jded") st.ded = parseFloat(t.value) || 0;
    else if (t.id === "cc-jstudent") st.student = t.checked;
    save(); calc();
  }
  app.addEventListener("input", onEdit);
  app.addEventListener("change", onEdit);
  app.addEventListener("click", function (e) {
    if (e.target.closest("#cc-jadd") && st.jobs.length < 4) { st.jobs.push({ job: "cleaner", hrs: 10 }); save(); draw(); track("cc_job_add"); }
    var del = e.target.closest(".cc-jdel");
    if (del && st.jobs.length > 1) { st.jobs.splice(+del.closest(".cc-job").dataset.i, 1); save(); draw(); }
  });
  document.addEventListener("cc:update", calc);
  draw();
})();

