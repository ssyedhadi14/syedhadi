/* PR points calculator: Australia (SkillSelect points test, 189/190/491) and Canada (Express Entry CRS, rules from 3 Nov 2026).
   Created by: Claude, 2026-12-01. Owner: Syed Hadi. Planning tool, not migration advice. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function val(form, name) { var el = form.elements[name]; if (!el) return ''; if (el.type === 'checkbox') return el.checked; return el.value; }
  function num(form, name) { var v = parseFloat(val(form, name)); return isNaN(v) ? 0 : v; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  /* ---------------- Tabs ---------------- */
  var tabs = $$('[data-pr-tab]');
  function show(which) {
    tabs.forEach(function (t) { var on = t.getAttribute('data-pr-tab') === which; t.classList.toggle('is-on', on); t.setAttribute('aria-selected', on ? 'true' : 'false'); });
    $$('[data-pr-panel]').forEach(function (p) { p.hidden = p.getAttribute('data-pr-panel') !== which; });
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { var w = t.getAttribute('data-pr-tab'); show(w); try { history.replaceState(null, '', '#' + w); } catch (e) {} }); });
  function fromHash() { var h = (location.hash || '').replace('#', ''); if (h === 'canada' || h === 'australia') { show(h); var el = document.getElementById('calculators'); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start' }); } }
  window.addEventListener('hashchange', fromHash);
  show(/canada/.test(location.hash) ? 'canada' : 'australia');
  if (/canada|australia/.test(location.hash)) setTimeout(fromHash, 60);

  /* ---------------- Australia ---------------- */
  var AU = { last: null };
  function auAge(a) { if (a < 18 || a >= 45) return 0; if (a < 25) return 25; if (a < 33) return 30; if (a < 40) return 25; return 15; }
  function auOver(y) { return y >= 8 ? 15 : y >= 5 ? 10 : y >= 3 ? 5 : 0; }
  function auIn(y) { return y >= 8 ? 20 : y >= 5 ? 15 : y >= 3 ? 10 : y >= 1 ? 5 : 0; }
  var AU_ENG = { competent: 0, proficient: 10, superior: 20 };
  var AU_EDU = { phd: 20, bachelor: 15, diploma: 10, recognised: 10, none: 0 };
  var AU_PARTNER = { single: 10, skilled: 10, english: 5, none: 0 };
  function auScore(f) {
    var age = num(f, 'age');
    var p = {
      age: auAge(age),
      english: AU_ENG[val(f, 'english')] || 0,
      exp: Math.min(20, auOver(num(f, 'over')) + auIn(num(f, 'inaus'))),
      education: AU_EDU[val(f, 'edu')] || 0,
      specialist: val(f, 'specialist') ? 10 : 0,
      ausStudy: val(f, 'ausstudy') ? 5 : 0,
      regional: val(f, 'regionalstudy') ? 5 : 0,
      py: val(f, 'py') ? 5 : 0,
      naati: val(f, 'naati') ? 5 : 0,
      partner: AU_PARTNER[val(f, 'partner')] || 0
    };
    var base = 0; for (var k in p) base += p[k];
    return { age: age, parts: p, base: base, eligibleAge: age >= 18 && age < 45 };
  }
  var RULES_DATE = '1 Dec 2026';
  var AU_MAX = { age: 30, english: 20, exp: 20, education: 20, specialist: 10, ausStudy: 5, regional: 5, py: 5, naati: 5, partner: 10 };
  var HA = 'https://immi.homeaffairs.gov.au', IR = 'https://www.canada.ca/en/immigration-refugees-citizenship';
  var AU_LINKS = [
    ['Points table for subclass 189, 190 and 491', HA + '/visas/getting-a-visa/visa-listing/skilled-independent-189/points-table'],
    ['Official Home Affairs points calculator', HA + '/help-support/tools/points-calculator'],
    ['SkillSelect: lodge and update your Expression of Interest', HA + '/visas/working-in-australia/skillselect'],
    ['SkillSelect invitation rounds and cut-offs', HA + '/visas/working-in-australia/skillselect/invitation-rounds'],
    ['Skilled occupation list (MLTSSL, STSOL, ROL)', HA + '/visas/working-in-australia/skill-occupation-list'],
    ['Skills assessment and assessing authorities', HA + '/visas/working-in-australia/skills-assessment'],
    ['ImmiAccount: lodge your visa application', 'https://online.immi.gov.au/lusc/login'],
    ['Find a registered migration agent (MARA)', 'https://www.mara.gov.au/']
  ];
  var CA_LINKS = [
    ['CRS criteria (official points grid)', IR + '/services/immigrate-canada/express-entry/check-score/crs-criteria.html'],
    ['2026 changes to Express Entry (3 Nov 2026)', IR + '/services/immigrate-canada/express-entry/changes.html'],
    ['High-wage occupations list', IR + '/services/immigrate-canada/express-entry/check-score/high-wage.html'],
    ['Official CRS tool', 'https://www.cic.gc.ca/english/immigrate/skilled/crs-tool.asp'],
    ['Express Entry rounds of invitations', IR + '/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html'],
    ['Language test equivalency charts (CLB)', IR + '/services/immigrate-canada/express-entry/documents/language-requirements/test-equivalency-charts.html'],
    ['Provincial Nominee Program', IR + '/services/immigrate-canada/provincial-nominees.html'],
    ['IRCC secure account: create your Express Entry profile', IR + '/services/application/account.html'],
    ['Find a licensed immigration consultant (CICC)', 'https://college-ic.ca/']
  ];
  var AU_LABEL = { age: 'Age', english: 'English', exp: 'Skilled employment (capped at 20)', education: 'Qualification', specialist: 'Specialist education (STEM research)', ausStudy: 'Australian study requirement', regional: 'Study in regional Australia', py: 'Professional Year', naati: 'Credentialled community language', partner: 'Partner skills or single' };

  function auRender() {
    var f = $('#au-form'); if (!f) return;
    if (String(val(f, 'age')).trim() === '') { $('#au-result').innerHTML = '<div class="prr-empty"><b>Enter your age to see your score</b><p>Your points, the subclass that fits you best and the fastest ways to add points appear here as you answer.</p></div>'; AU.last = null; return; }
    var r = auScore(f), list = val(f, 'list'), regionalOk = val(f, 'regionalok') !== 'no', occ = val(f, 'occ') || 'your occupation';
    var s189 = r.base, s190 = r.base + 5, s491 = r.base + 15;
    var can189 = list === 'mltssl' || list === 'unsure', can190 = list !== 'rol', can491 = regionalOk;
    var rows = [
      { v: '189', name: 'Skilled Independent', score: s189, ok: can189, note: can189 ? 'Permanent. No sponsor. Needs an MLTSSL occupation.' : 'Not open to STSOL or ROL occupations.' },
      { v: '190', name: 'Skilled Nominated', score: s190, ok: can190, note: can190 ? 'Permanent. +5 for state or territory nomination. Live in that state for 2 years (commitment).' : 'Not open to ROL occupations.' },
      { v: '491', name: 'Skilled Work Regional (Provisional)', score: s491, ok: can491, note: can491 ? '5 year provisional. +15 for state or family nomination. Path to PR through subclass 191 after 3 years.' : 'You said regional living does not work for you.' }
    ];
    var rec, why;
    if (!r.eligibleAge) { rec = 'Employer sponsored (186 / 482)'; why = 'You need to be under 45 when invited for 189, 190 and 491. Look at employer sponsored routes such as the Skills in Demand visa (482) leading to the Employer Nomination Scheme (186), which have their own age rules and exemptions.'; }
    else if (can189 && s189 >= 85) { rec = 'Subclass 189'; why = 'At ' + s189 + ' points you are in the range that has been invited for most occupations in recent rounds. Lodge a 189 EOI and add a parallel 190 EOI as a backup.'; }
    else if (can189 && s189 >= 65) { rec = 'Subclass 189 and 190 together'; why = 'Your 189 score is valid but may be below the cut-off for many occupations. Lodge EOIs for both and target states that list ' + esc(occ) + '.'; }
    else if (can190 && s190 >= 65 && s190 >= 75) { rec = 'Subclass 190'; why = 'State nomination lifts you to ' + s190 + ' points and keeps the PR outcome. Check which states nominate ' + esc(occ) + ' this program year.'; }
    else if (can491 && s491 >= 65) { rec = 'Subclass 491'; why = 'The 15 nomination points take you to ' + s491 + '. It is provisional, but it leads to PR through subclass 191 after 3 years of regional living and income requirements.'; }
    else if (can190 && s190 >= 65) { rec = 'Subclass 190'; why = 'You pass the 65 point test with nomination. Competition is tight, so work on the improvements below while you wait.'; }
    else { rec = 'Build points first'; why = 'You are below the 65 point pass mark for every subclass right now. The improvements below show the fastest ways to get there.'; }

    // improvements
    var tips = [];
    var eng = val(f, 'english');
    if (eng !== 'superior') tips.push({ g: eng === 'competent' ? 20 : 10, t: 'Superior English (for example IELTS 8 in each band) adds ' + (eng === 'competent' ? 20 : 10) + ' points. Usually the fastest lever.' });
    if (eng === 'competent') tips.push({ g: 10, t: 'Even Proficient English (IELTS 7 in each band) adds 10 points.' });
    if (!val(f, 'py')) tips.push({ g: 5, t: 'A Professional Year (accounting, ICT or engineering graduates in Australia) adds 5.' });
    if (!val(f, 'naati')) tips.push({ g: 5, t: 'A NAATI credentialled community language test adds 5.' });
    if (val(f, 'partner') === 'english') tips.push({ g: 5, t: 'If your partner gets a positive skills assessment (and is under 45), partner points rise from 5 to 10.' });
    if (val(f, 'partner') === 'none') tips.push({ g: 5, t: 'Your partner proving Competent English adds 5, or 10 with a skills assessment.' });
    var o = num(f, 'over'), i = num(f, 'inaus');
    if (r.parts.exp < 20) {
      var nextIn = i < 1 ? 1 : i < 3 ? 3 : i < 5 ? 5 : i < 8 ? 8 : null;
      if (nextIn) tips.push({ g: Math.min(20, auOver(o) + auIn(nextIn)) - r.parts.exp, t: 'Reaching ' + nextIn + (nextIn === 1 ? ' year' : ' years') + ' of skilled work in Australia adds ' + (Math.min(20, auOver(o) + auIn(nextIn)) - r.parts.exp) + ' points (experience is capped at 20 combined).' });
      var nextO = o < 3 ? 3 : o < 5 ? 5 : o < 8 ? 8 : null;
      if (nextO) tips.push({ g: Math.min(20, auOver(nextO) + auIn(i)) - r.parts.exp, t: 'Reaching ' + nextO + ' years of skilled work overseas adds ' + (Math.min(20, auOver(nextO) + auIn(i)) - r.parts.exp) + ' points.' });
    }
    var age = r.age, warn = '';
    if (age >= 32 && age < 33) warn = 'You are 32. Age points fall from 30 to 25 at 33, and age counts on the day you are invited, not when you lodge.';
    else if (age >= 39 && age < 40) warn = 'You are 39. Age points fall from 25 to 15 at 40. Timing matters.';
    else if (age >= 44 && age < 45) warn = 'You are 44. You must be invited before you turn 45.';
    else if (age >= 24 && age < 25) warn = 'Good news: at 25 your age points rise from 25 to 30.';
    tips = tips.filter(function (x) { return x.g > 0; }).sort(function (a, b) { return b.g - a.g; }).slice(0, 5);

    var html = '<div class="prr-top"><div><span class="prr-k">Your base score</span><b class="prr-score' + (r.base >= 65 ? ' is-pass' : '') + '">' + r.base + '</b><small>pass mark 65</small></div><div class="prr-rec"><span class="prr-k">Our pick for you</span><b>' + rec + '</b><p>' + why + '</p></div></div>';
    html += '<div class="prr-visas">' + rows.map(function (x) {
      var pass = x.ok && x.score >= 65;
      return '<div class="prr-visa' + (pass ? ' is-ok' : '') + (x.ok ? '' : ' is-off') + '"><span class="prr-v">' + x.v + '</span><b>' + x.score + '<small> pts</small></b><em>' + x.name + '</em><small>' + x.note + '</small></div>';
    }).join('') + '</div>';
    html += '<details class="prr-break" open><summary>Points breakdown</summary><ul>' + Object.keys(r.parts).map(function (k) { return '<li><span>' + AU_LABEL[k] + '</span><b>' + r.parts[k] + '</b></li>'; }).join('') + '</ul></details>';
    if (warn) html += '<p class="prr-warn">' + warn + '</p>';
    if (tips.length) html += '<div class="prr-tips"><span class="prr-k">Fastest ways to add points</span><ol>' + tips.map(function (x) { return '<li><b>+' + x.g + '</b> ' + x.t + '</li>'; }).join('') + '</ol></div>';
    html += '<p class="prr-ctx">Context: in the 15 October 2026 round, Home Affairs invited 20,000 people for subclass 189 across 159 occupations. Trades were invited from 65 points, many professions needed 80 or more. 65 is the floor, not a target.</p>';
    $('#au-result').innerHTML = html;

    AU.last = {
      country: 'Australia', headline: r.base + ' points (pass mark 65)', recommendation: rec, why: why.replace(/<[^>]+>/g, ''),
      lines: rows.map(function (x) { return 'Subclass ' + x.v + ' ' + x.name + ': ' + x.score + ' points' + (x.ok ? (x.score >= 65 ? ' (meets 65)' : ' (below 65)') : ' (not available for your list or choice)'); }),
      breakdown: Object.keys(r.parts).map(function (k) { return AU_LABEL[k] + ': ' + r.parts[k]; }),
      tips: tips.map(function (x) { return '+' + x.g + ': ' + x.t; }).concat(warn ? [warn] : []),
      occupation: occ,
      pdf: {
        file: 'australia-pr-points-report', kicker: 'PR points report  /  Australia', title: 'Your Australia PR points report',
        runHead: 'AUSTRALIA PR POINTS REPORT  /  SYEDCREATES.COM', rules: 'Points test as in force, ' + RULES_DATE,
        score: r.base, scoreLabel: 'Base score', scoreSub: 'points, pass mark 65',
        status: r.base >= 65 ? { text: 'Meets the 65 point pass mark', tone: 'ok' } : { text: (65 - r.base) + ' points below the pass mark', tone: 'low' },
        rec: rec, why: why, occupation: occ === 'your occupation' ? '' : occ,
        routesTitle: 'Your score by subclass',
        routes: rows.map(function (x) { return { tag: 'Subclass ' + x.v, name: x.name, val: x.ok ? String(x.score) : '-', unit: x.ok ? 'pts' : '', state: !x.ok ? 'off' : (x.score >= 65 ? 'ok' : 'low'), note: x.note }; }),
        breakdownSub: 'Base points before any state or regional nomination. Skilled employment is capped at 20 combined.',
        parts: Object.keys(r.parts).map(function (k) { return { label: AU_LABEL[k], val: r.parts[k], max: AU_MAX[k] || 0 }; }),
        totalLabel: 'Base score', tips: tips, warn: warn,
        context: 'In the 15 October 2026 round, the first of the 2026-27 program year, Home Affairs invited 20,000 people for subclass 189 across 159 occupations. Trades such as carpenters and electricians were invited from 65 points, while many professional occupations needed 80 or more. 65 is the floor, not a target.',
        links: AU_LINKS
      }
    };
  }

  /* ---------------- Canada CRS ---------------- */
  var CA = { last: null };
  var AGE_S = [0, 90, 95, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 95, 90, 85, 80, 75, 70, 65, 60, 55, 50, 45, 35, 25, 15, 5]; // index = age - 17, for ages 17 to 44
  var AGE_N = [0, 99, 105, 110, 110, 110, 110, 110, 110, 110, 110, 110, 110, 105, 99, 94, 88, 83, 77, 72, 66, 61, 55, 50, 39, 28, 17, 6];
  function caAge(a, sp) { if (a < 18 || a >= 45) return 0; var t = sp ? AGE_S : AGE_N; return t[a - 17] || 0; }
  var EDU = { none: [0, 0, 0], secondary: [28, 30, 2], oneyear: [84, 90, 6], twoyear: [91, 98, 7], bachelor: [112, 120, 8], two: [119, 128, 9], masters: [126, 135, 10], phd: [140, 150, 10] };
  function lang1(clb, sp) { if (clb < 4) return 0; if (clb <= 5) return 6; if (clb === 6) return sp ? 8 : 9; if (clb === 7) return sp ? 16 : 17; if (clb === 8) return sp ? 22 : 23; if (clb === 9) return sp ? 29 : 31; return sp ? 32 : 34; }
  function lang2(clb) { if (clb <= 4) return 0; if (clb <= 6) return 1; if (clb <= 8) return 3; return 6; }
  function cwe(y, sp) { var t = sp ? [0, 35, 46, 56, 63, 70] : [0, 40, 53, 64, 72, 80]; return t[Math.min(5, Math.max(0, Math.floor(y)))]; }
  function spLang(clb) { if (clb <= 4) return 0; if (clb <= 6) return 1; if (clb <= 8) return 3; return 5; }
  function spCwe(y) { return [0, 5, 7, 8, 9, 10][Math.min(5, Math.max(0, Math.floor(y)))]; }

  function caInputs(f) {
    return {
      marital: val(f, 'marital'), age: num(f, 'age'), edu: val(f, 'edu'),
      s: num(f, 'l_s'), l: num(f, 'l_l'), r: num(f, 'l_r'), w: num(f, 'l_w'),
      second: num(f, 'french'), french: num(f, 'french'),
      cwe: num(f, 'cwe'), hw: num(f, 'hw'), offer: num(f, 'offer'), fwe: num(f, 'fwe'),
      cert: val(f, 'cert'), pnp: val(f, 'pnp'), study: num(f, 'study'), sibling: val(f, 'sibling'),
      sp_edu: val(f, 'sp_edu'), sp_clb: num(f, 'sp_clb'), sp_cwe: num(f, 'sp_cwe'),
      teer: val(f, 'teer'), cat: val(f, 'cat'), trade: val(f, 'trade')
    };
  }
  function crs(x) {
    var sp = x.marital === 'spouse';
    var langs = [x.s, x.l, x.r, x.w], minL = Math.min.apply(null, langs);
    var core = { age: caAge(Math.floor(x.age), sp), education: (EDU[x.edu] || EDU.none)[sp ? 0 : 1], firstLang: 0, secondLang: 0 };
    langs.forEach(function (c) { core.firstLang += lang1(c, sp); });
    core.secondLang = Math.min(sp ? 22 : 24, 4 * lang2(x.second));
    var spouse = { education: 0, language: 0, work: 0 };
    if (sp) { spouse.education = (EDU[x.sp_edu] || EDU.none)[2]; spouse.language = 4 * spLang(x.sp_clb); spouse.work = spCwe(x.sp_cwe); }
    // skill transferability
    var eduHigh = ['two', 'masters', 'phd'].indexOf(x.edu) > -1, eduPost = ['oneyear', 'twoyear', 'bachelor'].indexOf(x.edu) > -1 || eduHigh;
    var c = Math.floor(x.cwe), fw = x.fwe;
    var a1 = 0; if (eduPost) { if (minL >= 9) a1 = eduHigh ? 50 : 25; else if (minL >= 7) a1 = eduHigh ? 25 : 13; }
    var a2 = 0; if (eduPost) { if (c >= 2) a2 = eduHigh ? 50 : 25; else if (c >= 1) a2 = eduHigh ? 25 : 13; }
    var eduT = Math.min(50, a1 + a2);
    var b1 = 0; if (fw >= 1) { var hi = fw >= 3; if (minL >= 9) b1 = hi ? 50 : 25; else if (minL >= 7) b1 = hi ? 25 : 13; }
    var b2 = 0; if (fw >= 1) { var hi2 = fw >= 3; if (c >= 2) b2 = hi2 ? 50 : 25; else if (c >= 1) b2 = hi2 ? 25 : 13; }
    var fwT = Math.min(50, b1 + b2);
    var certT = 0; if (x.cert === 'yes') { if (minL >= 7) certT = 50; else if (minL >= 5) certT = 25; }
    var transfer = Math.min(100, eduT + fwT + certT);
    // Labour Market Integration factor (from 3 Nov 2026): work-length + high-wage bonus, or job offer, whichever is higher
    var workLen = cwe(c, sp), hwBonus = c >= 1 ? x.hw : 0;
    var lmiWork = workLen + hwBonus, lmi = Math.max(lmiWork, x.offer);
    var lmiNote = x.offer > lmiWork ? 'job offer' : (lmiWork > 0 ? 'Canadian experience' : '');
    // additional
    var add = { pnp: x.pnp === 'yes' ? 600 : 0, study: x.study, sibling: x.sibling === 'yes' ? 15 : 0, french: 0 };
    if (x.french >= 7) add.french = minL >= 5 ? 50 : 25;
    var sum = function (o) { var t = 0; for (var k in o) t += o[k]; return t; };
    var addT = Math.min(600, sum(add));
    var total = sum(core) + sum(spouse) + transfer + lmi + addT;
    return { total: Math.min(1200, total), core: core, spouse: spouse, transfer: transfer, transferParts: { eduT: eduT, fwT: fwT, certT: certT }, lmi: lmi, lmiNote: lmiNote, add: add, minL: minL, sp: sp };
  }
  var CAT = { health: 'Health care and social services', stem: 'STEM', trades: 'Trades', education: 'Education', transport: 'Transport', doctor: 'Medical doctors with Canadian work experience', research: 'Researchers with Canadian work experience', senior: 'Senior managers with Canadian work experience', military: 'Skilled military recruits (Canadian Armed Forces job offer)' };

  function caRender() {
    var f = $('#ca-form'); if (!f) return;
    var sb = $('#ca-spouse'); if (sb) sb.hidden = val(f, 'marital') !== 'spouse';
    if (String(val(f, 'age')).trim() === '') { $('#ca-result').innerHTML = '<div class="prr-empty"><b>Enter your age to see your CRS score</b><p>Your score out of 1,200, the programs you qualify for and the fastest ways to add points appear here as you answer.</p></div>'; CA.last = null; return; }
    var x = caInputs(f), r = crs(x);
    var spBox = $('#ca-spouse'); if (spBox) spBox.hidden = x.marital !== 'spouse';
    // program eligibility (simplified)
    var progs = [];
    var teerOk = x.teer === '01' || x.teer === '23';
    var cecLang = x.teer === '01' ? r.minL >= 7 : r.minL >= 5;
    progs.push({ n: 'Canadian Experience Class (CEC)', ok: x.cwe >= 1 && teerOk && cecLang, why: x.cwe >= 1 ? (teerOk ? (cecLang ? 'You have 1+ year of skilled Canadian work and enough language.' : 'Needs CLB ' + (x.teer === '01' ? 7 : 5) + ' in all four abilities.') : 'Needs skilled (TEER 0 to 3) work.') : 'Needs 1 year of skilled work in Canada in the last 3 years.' });
    var fswOk = (x.fwe >= 1 || x.cwe >= 1) && r.minL >= 7 && x.edu !== 'none' && teerOk;
    progs.push({ n: 'Federal Skilled Worker (FSW)', ok: fswOk, why: fswOk ? 'Looks eligible. You also need 67/100 on the FSW selection grid and proof of funds unless you can work in Canada with a job offer.' : 'Needs 1 year continuous skilled work, CLB 7 in all four abilities and an assessed education credential.' });
    var fstLang = x.s >= 5 && x.l >= 5 && x.r >= 4 && x.w >= 4;
    var fstOk = x.trade === 'yes' && fstLang && (x.cert === 'yes' || x.offer > 0);
    progs.push({ n: 'Federal Skilled Trades (FST)', ok: fstOk, why: x.trade === 'yes' ? (fstOk ? 'Looks eligible: trade, language and a certificate or job offer.' : 'Needs CLB 5 speaking and listening, CLB 4 reading and writing, and a certificate of qualification or a valid job offer.') : 'Only for skilled trade occupations.' });
    var anyEE = progs.some(function (p) { return p.ok; });
    var cats = [];
    if (x.french >= 7) cats.push('French-language proficiency');
    if (x.cat && CAT[x.cat]) cats.push(CAT[x.cat]);

    // recommendation
    var t = r.total, rec, why;
    if (!anyEE) { rec = 'Provincial Nominee Program (base stream) or build eligibility'; why = 'From your answers you do not yet meet an Express Entry program. Provincial base streams, the Atlantic Immigration Program and the rural and francophone community pilots have their own rules and are worth checking.'; }
    else if (x.pnp === 'yes') { rec = 'Express Entry with your provincial nomination'; why = 'A nomination adds 600 points. PNP draws in November 2026 were reported in the high 600s, so you should be well placed.'; }
    else if (x.french >= 7) { rec = 'Express Entry, French-language proficiency draws'; why = 'French draws have run at far lower cut-offs (around 400 in a 25 November 2026 round, as reported). Keep your profile active for French and general draws.'; }
    else if (t >= 540) { rec = 'Express Entry, general and category draws'; why = 'At ' + t + ' you are above most recent cut-offs, including the 547 reported for a 26 November 2026 STEM round.'; }
    else if (t >= 505 && x.cwe >= 1) { rec = 'Express Entry, Canadian Experience Class draws'; why = 'CEC rounds in 2026 ran roughly 508 to 519 before the 3 November changes. You are in range, but cut-offs may rise as scores are recalculated.'; }
    else if (cats.length) { rec = 'Express Entry, category-based draws (' + cats[0] + ')'; why = 'Category rounds often invite below general cut-offs. Make sure your NOC code and work dates match the category list exactly.'; }
    else { rec = 'Express Entry plus a provincial nomination'; why = 'At ' + t + ' a general invitation is unlikely right now. Enter the pool and target provincial streams that match your occupation; a nomination adds 600 points.'; }

    // improvements (simulate)
    var tips = [];
    function trySim(label, mod) { var y = JSON.parse(JSON.stringify(x)); mod(y); var g = crs(y).total - t; if (g > 0) tips.push({ g: g, t: label }); }
    if (r.minL < 9) trySim('CLB 9 in all four English abilities (for example IELTS 7 reading, 7 writing, 7 speaking, 8 listening).', function (y) { y.s = Math.max(y.s, 9); y.l = Math.max(y.l, 9); y.r = Math.max(y.r, 9); y.w = Math.max(y.w, 9); });
    if (r.minL < 10) trySim('CLB 10 in all four English abilities.', function (y) { y.s = Math.max(y.s, 10); y.l = Math.max(y.l, 10); y.r = Math.max(y.r, 10); y.w = Math.max(y.w, 10); });
    if (x.french < 7) trySim('French at NCLC 7 in all four abilities (TEF or TCF). Also counts for French category draws.', function (y) { y.french = 7; y.second = 7; });
    if (['none', 'secondary', 'oneyear', 'twoyear', 'bachelor'].indexOf(x.edu) > -1) trySim('A second assessed post-secondary credential or a master\'s degree.', function (y) { y.edu = 'two'; });
    if (x.cwe < 1) trySim('One year of skilled work in Canada.', function (y) { y.cwe = 1; });
    else if (x.cwe < 2) trySim('A second year of skilled Canadian work.', function (y) { y.cwe = 2; });
    if (x.cwe >= 1 && x.hw < 70) trySim('Canadian experience in a higher-wage occupation tier (up to +70).', function (y) { y.hw = 70; });
    if (x.marital === 'spouse' && x.sp_clb < 9) trySim('Your spouse taking an English test (CLB 9).', function (y) { y.sp_clb = 9; });
    if (x.pnp !== 'yes') tips.push({ g: 600, t: 'A provincial nomination through an Express Entry linked stream.' });
    tips.sort(function (a, b) { return b.g - a.g; }); tips = tips.slice(0, 6);

    var s = function (o) { var q = 0; for (var k in o) q += o[k]; return q; };
    var html = '<div class="prr-top"><div><span class="prr-k">Your CRS score</span><b class="prr-score' + (t >= 500 ? ' is-pass' : '') + '">' + t + '</b><small>out of 1,200</small></div><div class="prr-rec"><span class="prr-k">Our pick for you</span><b>' + rec + '</b><p>' + why + '</p></div></div>';
    html += '<div class="prr-visas">' + progs.map(function (p) { return '<div class="prr-visa' + (p.ok ? ' is-ok' : ' is-off') + '"><span class="prr-v">' + (p.ok ? 'Eligible' : 'Not yet') + '</span><em>' + p.n + '</em><small>' + p.why + '</small></div>'; }).join('') + '</div>';
    if (cats.length) html += '<p class="prr-cats"><span class="prr-k">Category draws you may match</span>' + cats.map(function (c) { return '<span class="prr-chip">' + esc(c) + '</span>'; }).join('') + '</p>';
    var bk = [
      ['Age', r.core.age], ['Education', r.core.education], ['First official language', r.core.firstLang], ['Second official language', r.core.secondLang],
      ['Spouse factors', s(r.spouse)], ['Skill transferability (max 100)', r.transfer],
      ['Labour Market Integration' + (r.lmiNote ? ' (' + r.lmiNote + ')' : ''), r.lmi],
      ['Provincial nomination', r.add.pnp], ['French bonus', r.add.french], ['Study in Canada', r.add.study], ['Sibling in Canada', r.add.sibling]
    ];
    html += '<details class="prr-break" open><summary>Points breakdown</summary><ul>' + bk.map(function (b) { return '<li><span>' + b[0] + '</span><b>' + b[1] + '</b></li>'; }).join('') + '</ul></details>';
    if (tips.length) html += '<div class="prr-tips"><span class="prr-k">Fastest ways to add points</span><ol>' + tips.map(function (z) { return '<li><b>+' + z.g + '</b> ' + z.t + '</li>'; }).join('') + '</ol></div>';
    html += '<p class="prr-ctx">Uses the CRS rules in force from 3 November 2026, including the new Labour Market Integration factor. Reported November 2026 cut-offs: STEM 547, French 401, PNP 673.</p>';
    $('#ca-result').innerHTML = html;

    CA.last = {
      country: 'Canada', headline: t + ' CRS points (out of 1,200)', recommendation: rec, why: why,
      lines: progs.map(function (p) { return p.n + ': ' + (p.ok ? 'looks eligible' : 'not yet') + '. ' + p.why; }).concat(cats.length ? ['Category draws you may match: ' + cats.join(', ')] : []),
      breakdown: bk.map(function (b) { return b[0] + ': ' + b[1]; }),
      tips: tips.map(function (z) { return '+' + z.g + ': ' + z.t; }),
      occupation: val(f, 'occ') || '',
      pdf: (function () {
        var sp = x.marital === 'spouse';
        var mx = [sp ? 100 : 110, sp ? 140 : 150, sp ? 128 : 136, sp ? 22 : 24, 40, 100, 150, 600, 50, 30, 15];
        return {
          file: 'canada-crs-report', kicker: 'PR points report  /  Canada Express Entry', title: 'Your Canada CRS score report',
          runHead: 'CANADA CRS REPORT  /  SYEDCREATES.COM', rules: 'CRS rules from 3 Nov 2026',
          score: t, scoreLabel: 'CRS score', scoreSub: 'out of 1,200',
          status: t >= 500 ? { text: 'Competitive for recent draws', tone: 'ok' } : { text: 'Below recent general cut-offs', tone: 'low' },
          rec: rec, why: why, occupation: val(f, 'occ') || '',
          routesTitle: 'Programs you can enter the pool through',
          routes: progs.map(function (p) { return { tag: p.ok ? 'Eligible' : 'Not yet', name: p.n, state: p.ok ? 'ok' : 'off', note: p.why }; }),
          cats: cats,
          breakdownSub: sp ? 'Scored as married or common-law with your spouse coming with you.' : 'Scored as single, or with a spouse who is Canadian or not coming.',
          parts: bk.map(function (b, i) { return { label: b[0].replace(' (max 100)', ''), val: b[1], max: mx[i] }; }),
          totalLabel: 'CRS score', tips: tips, warn: '',
          context: 'Reported November 2026 cut-offs: STEM 547, French 401, PNP 673. Canadian Experience Class rounds ran roughly 508 to 519 before the 3 November changes.',
          links: CA_LINKS
        };
      })()
    };
  }

  /* ---------------- Eye icons: points tiers per section ---------------- */
  $$('.pr-eye').forEach(function (b) {
    b.addEventListener('click', function () {
      var box = document.getElementById(b.getAttribute('aria-controls')); if (!box) return;
      var open = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', open ? 'false' : 'true'); box.hidden = open;
    });
  });

  /* ---------------- Videos: load the player only on play ---------------- */
  $$('.yt-frame').forEach(function (f) {
    function play() {
      var id = f.getAttribute('data-id'); if (!id || f.querySelector('iframe')) return;
      var i = document.createElement('iframe');
      i.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      i.title = f.getAttribute('data-title') || 'YouTube video';
      i.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      i.setAttribute('allowfullscreen', ''); f.innerHTML = ''; f.appendChild(i);
    }
    f.addEventListener('click', play);
    f.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); play(); } });
  });

  /* ---------------- PDF download ---------------- */
  var pdfP = null;
  function pdfLib() {
    if (window.PRReportPDF) return Promise.resolve();
    if (!pdfP) pdfP = new Promise(function (res, rej) { var sc = document.createElement('script'); sc.src = '/assets/pr-report-pdf.js?v=20261201f'; sc.onload = res; sc.onerror = function () { pdfP = null; rej(new Error('load')); }; document.head.appendChild(sc); });
    return pdfP;
  }
  $$('[data-pr-pdf]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var which = btn.getAttribute('data-pr-pdf'), data = which === 'canada' ? CA.last : AU.last;
      var msg = btn.parentNode.querySelector('.pr-dl-msg');
      if (!data) { msg.textContent = 'Fill in the calculator first, starting with your age.'; return; }
      var nm = document.querySelector('[data-pr-mail="' + which + '"] [name=name]');
      var spec = Object.assign({}, data.pdf, { name: nm ? nm.value.trim().slice(0, 60) : '' });
      btn.disabled = true; msg.textContent = 'Building your PDF...';
      pdfLib().then(function () { return window.PRReportPDF.save(spec); })
        .then(function () { btn.disabled = false; msg.textContent = 'Downloaded. Check your downloads folder.'; if (window.gtag) try { window.gtag('event', 'pr_report_pdf', { country: which }); } catch (x) {} })
        .catch(function () { btn.disabled = false; msg.textContent = 'Could not build the PDF. Check your connection and try again.'; });
    });
  });

  /* ---------------- Wiring ---------------- */
  var au = $('#au-form'), ca = $('#ca-form');
  if (au) { au.addEventListener('input', auRender); au.addEventListener('change', auRender); auRender(); }
  if (ca) { ca.addEventListener('input', caRender); ca.addEventListener('change', caRender); caRender(); }

  $$('[data-pr-mail]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var which = form.getAttribute('data-pr-mail'), data = which === 'canada' ? CA.last : AU.last, msg = form.querySelector('.prm-msg'), btn = form.querySelector('button');
      var email = (form.elements.email.value || '').trim(), name = (form.elements.name.value || '').trim();
      if (!data) { msg.textContent = 'Fill in the calculator first, starting with your age.'; return; }
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { msg.textContent = 'Enter a valid email address.'; return; }
      if (!form.elements.consent.checked) { msg.textContent = 'Tick the box so we can send you this one email.'; return; }
      btn.disabled = true; msg.textContent = 'Sending your report...';
      fetch('/api/pr-report', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: email, name: name, report: data, link: location.origin + location.pathname + '#' + which }) })
        .then(function (r) { return r.json().catch(function () { return { ok: false, error: 'Unexpected response.' }; }); })
        .then(function (j) {
          btn.disabled = false;
          msg.textContent = j.ok ? 'Sent. Check your inbox (and the spam folder) in a minute.' : (j.error || 'Could not send right now. Try again shortly.');
          if (j.ok && window.gtag) try { window.gtag('event', 'pr_report_sent', { country: which }); } catch (x) {}
        })
        .catch(function () { btn.disabled = false; msg.textContent = 'Could not reach the server. Check your connection and try again.'; });
    });
  });
})();
