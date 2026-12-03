/* Canada map page (/canada).
   Created by: Claude (for Syed Hadi) | Date: 2026-12-03
   Purpose: draw-in animation, province and city highlight, side panel, chips and an optional autoplay tour.
   Owner: Syed Hadi (syedcreates.com) | Usage: loaded with defer from site/canada.html only */
(function () {
  'use strict';
  var map = document.getElementById('ca-map');
  var dataEl = document.getElementById('ca-data');
  if (!map || !dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var P = D.provinces;
  var svg = map.querySelector('svg');
  var hl = document.getElementById('ca-hl');
  var provs = [].slice.call(map.querySelectorAll('.ca-prov'));
  var cities = [].slice.call(map.querySelectorAll('.ca-city'));
  var chips = [].slice.call(document.querySelectorAll('.ca-chip'));
  var playBtn = document.getElementById('ca-play');
  var el = {
    k: document.getElementById('ca-pk'), n: document.getElementById('ca-pn'), b: document.getElementById('ca-pbl'),
    c: document.getElementById('ca-pc'), h: document.getElementById('ca-ph2'), w: document.getElementById('ca-pw')
  };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var order = provs.map(function (g) { return g.getAttribute('data-id'); });
  var current = null, timer = null, playing = false, inView = false, idx = -1;
  var home = { k: el.k.textContent, n: el.n.textContent, b: el.b.textContent, c: el.c.textContent, h: el.h.textContent, w: el.w.textContent };

  function money(n) { return 'CA$' + n.toFixed(2); }
  function year(n) { return 'CA$' + n.toLocaleString('en-CA'); }

  function select(id) {
    var p = P[id];
    if (!p) return;
    current = id;
    provs.forEach(function (g) { g.classList.toggle('is-act', g.getAttribute('data-id') === id); });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-id') === id ? 'true' : 'false'); });
    cities.forEach(function (c) { c.classList.toggle('is-act', c.getAttribute('data-prov') === id); });
    map.classList.add('has-act');
    var g = map.querySelector('.ca-prov[data-id="' + id + '"] path');
    if (g && hl) { hl.setAttribute('d', g.getAttribute('d')); hl.classList.add('on'); }
    el.k.textContent = p.kind === 'territory' ? 'Territory' : 'Province';
    el.n.textContent = p.name;
    el.b.textContent = p.blurb;
    el.c.textContent = p.capital;
    el.h.textContent = p.hubs.length ? p.hubs.map(function (h) { return h.name + ' (#' + h.rank + ')'; }).join(', ') : 'None in the CBRE top 50';
    el.w.textContent = p.wage ? money(p.wage) + ' an hour, about ' + year(p.year) + ' a year' : 'Not published by Job Bank for this territory';
  }

  function clear() {
    current = null;
    provs.forEach(function (g) { g.classList.remove('is-act'); });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
    cities.forEach(function (c) { c.classList.remove('is-act'); });
    map.classList.remove('has-act');
    if (hl) hl.classList.remove('on');
    el.k.textContent = home.k; el.n.textContent = home.n; el.b.textContent = home.b;
    el.c.textContent = home.c; el.h.textContent = home.h; el.w.textContent = home.w;
  }

  function setPlaying(on) {
    playing = on;
    playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
    playBtn.querySelector('.ca-play-t').textContent = on ? 'Pause tour' : 'Play tour';
    if (timer) { clearInterval(timer); timer = null; }
    if (on) {
      timer = setInterval(function () {
        if (!inView || document.hidden) return;
        idx = (idx + 1) % order.length;
        select(order[idx]);
      }, 3200);
    }
  }

  function user(id) { setPlaying(false); idx = order.indexOf(id); select(id); }

  provs.forEach(function (g) {
    var id = g.getAttribute('data-id');
    g.addEventListener('mouseenter', function () { if (window.matchMedia('(hover: hover)').matches) user(id); });
    g.addEventListener('click', function () { user(id); });
    g.addEventListener('focus', function () { user(id); });
    g.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); user(id); }
    });
  });
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      var id = c.getAttribute('data-id');
      if (current === id) { setPlaying(false); clear(); return; }
      user(id);
    });
  });
  playBtn.addEventListener('click', function () { setPlaying(!playing); if (playing) { idx = Math.max(idx, -1); } });

  function afterIntro() {
    provs.forEach(function (g) { g.classList.add('done'); });
  }

  function start() {
    map.classList.add('is-in');
    inView = true;
    var total = (order.length * 110 + 1900);
    setTimeout(afterIntro, total);
    if (!reduce) setTimeout(function () { if (!current) { idx = -1; setPlaying(true); } }, total + 600);
  }

  if ('IntersectionObserver' in window) {
    var seen = false;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        inView = e.isIntersecting;
        if (e.isIntersecting && !seen) { seen = true; start(); }
      });
    }, { threshold: 0.25 });
    io.observe(map);
  } else {
    start();
  }
})();
