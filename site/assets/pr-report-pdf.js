/* Created by: Claude
   Date: 2026-12-01
   Purpose: Downloadable PR points report (Australia or Canada) for /pr-points-calculator.
            A4 vector PDF built in the browser with jsPDF. Editorial layout in a navy and blue palette:
            navy cover band, large thin score numeral, measured text blocks, factor bars, sources.
            Nothing is uploaded; the PDF is generated on the visitor's device.
   Owner: Syed Hadi
   Usage: PRReportPDF.save(data)  where data = AU.last.pdf or CA.last.pdf from pr-calculator.js */
(function () {
  'use strict';
  var W = 595.28, H = 841.89, M = 48, FOOT = 46;
  var C = {
    navy: [10, 22, 52], navy2: [20, 38, 86], blue: [37, 99, 235], blueL: [147, 178, 255], blueSoft: [234, 241, 255],
    ink: [15, 23, 42], ink2: [71, 85, 105], ink3: [120, 133, 155], line: [222, 228, 238], faint: [247, 249, 252],
    white: [255, 255, 255], green: [5, 150, 105], greenSoft: [220, 246, 236], amber: [180, 95, 6], amberSoft: [254, 243, 219],
    grey: [100, 116, 139], greySoft: [238, 241, 246]
  };
  var FONTS = [
    ['PlusJakarta-ExtraBold.ttf', 'Display', 'extrabold'], ['PlusJakarta-Bold.ttf', 'Display', 'bold'],
    ['Inter-Regular.ttf', 'Inter', 'normal'], ['Inter-Medium.ttf', 'Inter', 'medium'], ['Inter-SemiBold.ttf', 'Inter', 'bold'],
    ['JetBrainsMono-Medium.ttf', 'Mono', 'normal']
  ];
  var VER = '20261103b', libP = null, fontData = null;

  function loadScript(src) {
    return new Promise(function (res, rej) { var s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = function () { rej(new Error('Could not load ' + src)); }; document.head.appendChild(s); });
  }
  function b64(buf) { var u = new Uint8Array(buf), s = '', CH = 0x8000; for (var i = 0; i < u.length; i += CH) s += String.fromCharCode.apply(null, u.subarray(i, i + CH)); return btoa(s); }
  function ready() {
    if (libP) return libP;
    libP = Promise.all([
      (window.jspdf && window.jspdf.jsPDF) ? Promise.resolve() : loadScript('/assets/jspdf.umd.min.js?v=252'),
      Promise.all(FONTS.map(function (f) { return fetch('/assets/fonts/' + f[0] + '?v=' + VER).then(function (r) { if (!r.ok) throw new Error('font ' + f[0]); return r.arrayBuffer(); }).then(b64); }))
    ]).then(function (r) { fontData = r[1]; });
    libP.catch(function () { libP = null; });
    return libP;
  }
  function clean(t) { return String(t == null ? '' : t).replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&#39;|&rsquo;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim(); }

  function R(doc) { this.d = doc; this.y = M; this.page = 1; }
  var P = R.prototype;
  P.fill = function (c) { this.d.setFillColor(c[0], c[1], c[2]); return this; };
  P.stroke = function (c) { this.d.setDrawColor(c[0], c[1], c[2]); return this; };
  P.font = function (fam, sty, size, col) { this.d.setFont(fam, sty); this.d.setFontSize(size); if (col) this.d.setTextColor(col[0], col[1], col[2]); return this; };
  P.tw = function (t) { return this.d.getTextWidth(String(t)); };
  P.wrap = function (t, w) { return this.d.splitTextToSize(String(t), w); };
  P.keep = function (h) { var room = H - FOOT - 10; if (this.y + h > room && h < room - 62) this.newPage(); };
  P.need = function (h) { if (this.y + h > H - FOOT - 10) this.newPage(); };
  P.newPage = function () {
    this.d.addPage(); this.page++;
    // slim running header
    this.fill(C.navy).d.rect(0, 0, W, 6, 'F');
    this.font('Mono', 'normal', 7.5, C.ink3); this.d.text(this.runHead, M, 30);
    this.fill(C.blue).d.rect(M, 38, 26, 2.5, 'F');
    this.y = 62;
  };
  P.label = function (t, col) {
    this.font('Mono', 'normal', 7.8, col || C.blue);
    this.d.text(String(t).toUpperCase().split('').join(' '), M, this.y);
    this.y += 10;
  };
  P.section = function (t, sub) {
    var subLines = []; if (sub) { this.font('Inter', 'normal', 9.5); subLines = this.wrap(sub, W - 2 * M); }
    this.need(44 + subLines.length * 13);
    this.y += 8;
    this.stroke(C.line); this.d.setLineWidth(0.8); this.d.line(M, this.y, W - M, this.y);
    this.y += 20;
    this.font('Display', 'extrabold', 17, C.ink); this.d.text(t, M, this.y); this.y += 8;
    if (subLines.length) { this.y += 6; this.font('Inter', 'normal', 9.5, C.ink2); var self = this; subLines.forEach(function (l) { self.d.text(l, M, self.y + 4); self.y += 13; }); }
    this.y += 10;
  };
  P.para = function (t, size, col, lh) {
    var self = this; size = size || 9.5; lh = lh || size * 1.45;
    this.font('Inter', 'normal', size, col || C.ink2);
    this.wrap(clean(t), W - 2 * M).forEach(function (l) { self.need(lh); self.d.text(l, M, self.y + size * 0.8); self.y += lh; });
    this.y += 4;
  };

  // ---------- page 1: cover band ----------
  P.cover = function (o) {
    var d = this.d, self = this, bandH = 300;
    this.fill(C.navy).d.rect(0, 0, W, bandH, 'F');
    // quiet geometric texture on the right of the band
    this.fill(C.blue).d.rect(M, 46, 30, 3, 'F');
    this.font('Mono', 'normal', 8, C.blueL); d.text(o.kicker.toUpperCase().split('').join(' '), M, 70);
    // title, measured to fit the left column
    var tw = 260, size = 30, lines;
    do { this.font('Display', 'extrabold', size, C.white); lines = this.wrap(o.title, tw); size -= 1; } while (lines.length > 3 && size > 20);
    var ty = 110; lines.forEach(function (l) { d.text(l, M, ty); ty += size * 1.12; });
    this.font('Inter', 'normal', 9.5, [196, 208, 236]);
    var meta = this.wrap(o.meta, tw); ty += 6; meta.forEach(function (l) { d.text(l, M, ty); ty += 13; });
    // score block on the right
    var sx = W - M;
    this.font('Mono', 'normal', 7.8, C.blueL); d.text(o.scoreLabel.toUpperCase().split('').join(' '), sx, 104, { align: 'right' });
    var ss = 104; this.font('Inter', 'normal', ss, C.white);
    while (this.tw(String(o.score)) > 220 && ss > 60) { ss -= 4; this.font('Inter', 'normal', ss, C.white); }
    d.text(String(o.score), sx + 4, 104 + ss * 0.86, { align: 'right' });
    var by = 104 + ss * 0.86 + 22;
    this.font('Inter', 'medium', 10, [196, 208, 236]); d.text(o.scoreSub, sx, by, { align: 'right' });
    // status pill
    var pill = o.status, pc = pill.tone === 'ok' ? C.green : pill.tone === 'low' ? C.amber : C.blue;
    this.font('Inter', 'bold', 8.5); var pw = this.tw(pill.text) + 22;
    this.fill(pc).d.roundedRect(sx - pw, by + 12, pw, 20, 10, 10, 'F');
    this.font('Inter', 'bold', 8.5, C.white); d.text(pill.text, sx - pw / 2, by + 25.5, { align: 'center' });
    // name line at the bottom of the band
    this.stroke(C.navy2); d.setLineWidth(0.8); d.line(M, bandH - 46, W - M, bandH - 46);
    this.font('Mono', 'normal', 7.5, [150, 168, 210]);
    d.text(o.foot1, M, bandH - 26); d.text(o.foot2, W - M, bandH - 26, { align: 'right' });
    this.y = bandH + 34;
    self.runHead = o.runHead;
  };

  P.recommend = function (o) {
    var d = this.d, self = this, pad = 16, w = W - 2 * M;
    this.font('Display', 'bold', 17); var rl = this.wrap(clean(o.rec), w - 2 * pad - 8);
    this.font('Inter', 'normal', 9.8); var wl = this.wrap(clean(o.why), w - 2 * pad - 8);
    var h = pad + 12 + rl.length * 21 + 6 + wl.length * 14 + pad - 4;
    this.need(h + 6);
    this.fill(C.blueSoft).d.roundedRect(M, this.y, w, h, 8, 8, 'F');
    this.fill(C.blue).d.rect(M, this.y, 4, h, 'F');
    var y = this.y + pad + 4;
    this.font('Mono', 'normal', 7.8, C.blue); d.text('RECOMMENDED ROUTE'.split('').join(' '), M + pad + 4, y); y += 20;
    this.font('Display', 'bold', 17, C.ink); rl.forEach(function (l) { d.text(l, M + pad + 4, y); y += 21; });
    y += 2; this.font('Inter', 'normal', 9.8, C.ink2); wl.forEach(function (l) { d.text(l, M + pad + 4, y); y += 14; });
    this.y += h + 8;
  };

  P.routes = function (list) {
    if (!list || !list.length) return;
    var d = this.d, self = this, n = list.length, gap = 10, cw = (W - 2 * M - gap * (n - 1)) / n, pad = 12;
    var meas = list.map(function (r) {
      self.font('Inter', 'bold', 10); var nl = self.wrap(clean(r.name), cw - 2 * pad);
      self.font('Inter', 'normal', 8.4); var tl = self.wrap(clean(r.note), cw - 2 * pad);
      return { nl: nl, tl: tl };
    });
    var hasVal = list.some(function (r) { return r.val; });
    var maxN = Math.max.apply(null, meas.map(function (m) { return m.nl.length; }));
    var maxT = Math.max.apply(null, meas.map(function (m) { return m.tl.length; }));
    var nameTop = pad + 32, nameEnd = nameTop + (maxN - 1) * 13, valBase = nameEnd + 32, noteTop = hasVal ? valBase + 16 : nameEnd + 17;
    var h = noteTop + (maxT - 1) * 11.5 + pad + 4;
    this.need(h + 4);
    list.forEach(function (r, i) {
      var x = M + i * (cw + gap), y = self.y, m = meas[i];
      var tone = r.state === 'ok' ? [C.green, C.greenSoft] : r.state === 'low' ? [C.amber, C.amberSoft] : [C.grey, C.greySoft];
      self.fill(C.white).stroke(r.state === 'ok' ? C.green : C.line); d.setLineWidth(r.state === 'ok' ? 1.2 : 0.8);
      d.roundedRect(x, y, cw, h, 8, 8, 'FD');
      self.font('Inter', 'bold', 7.6); var tw = self.tw(r.tag) + 14;
      self.fill(tone[1]).d.roundedRect(x + pad, y + pad, tw, 15, 7.5, 7.5, 'F');
      self.font('Inter', 'bold', 7.6, tone[0]); d.text(r.tag, x + pad + 7, y + pad + 10.4);
      var yy = y + nameTop;
      self.font('Inter', 'bold', 10, C.ink); m.nl.forEach(function (l) { d.text(l, x + pad, yy); yy += 13; });
      if (hasVal) {
        self.font('Inter', 'normal', 26, r.state === 'off' ? C.ink3 : C.ink); d.text(String(r.val || ''), x + pad, y + valBase);
        if (r.unit) { var vw = self.tw(String(r.val || '')); self.font('Inter', 'normal', 9, C.ink3); d.text(r.unit, x + pad + vw + 4, y + valBase); }
      }
      yy = y + noteTop;
      self.font('Inter', 'normal', 8.4, C.ink2); m.tl.forEach(function (l) { d.text(l, x + pad, yy); yy += 11.5; });
    });
    this.y += h + 10;
  };

  P.chips = function (title, items) {
    if (!items || !items.length) return;
    var d = this.d, self = this;
    this.need(40); this.label(title, C.ink3); this.y += 2;
    var x = M;
    items.forEach(function (t) {
      self.font('Inter', 'medium', 8.6); var w = self.tw(t) + 18;
      if (x + w > W - M) { x = M; self.y += 22; self.need(22); }
      self.fill(C.blueSoft).d.roundedRect(x, self.y, w, 17, 8.5, 8.5, 'F');
      self.font('Inter', 'medium', 8.6, C.navy2); d.text(t, x + 9, self.y + 11.6);
      x += w + 6;
    });
    this.y += 30;
  };

  P.bars = function (parts, total, totalLabel) {
    var d = this.d, self = this, w = W - 2 * M, valW = 70;
    parts.forEach(function (p) {
      self.font('Inter', 'medium', 9.4); var ll = self.wrap(clean(p.label), w - valW - 10);
      var rh = ll.length * 12 + 16;
      self.need(rh);
      var y = self.y;
      self.font('Inter', 'medium', 9.4, p.val > 0 ? C.ink : C.ink3); ll.forEach(function (l, i) { d.text(l, M, y + 9 + i * 12); });
      self.font('Inter', 'bold', 9.4, p.val > 0 ? C.ink : C.ink3); d.text(String(p.val), W - M - 34, y + 9, { align: 'right' });
      self.font('Inter', 'normal', 8, C.ink3); d.text('/ ' + p.max, W - M - 30, y + 9);
      var by = y + ll.length * 12 + 2;
      self.fill(C.greySoft).d.roundedRect(M, by, w, 3.5, 1.75, 1.75, 'F');
      var fw = p.max > 0 ? Math.max(0, Math.min(1, p.val / p.max)) * w : 0;
      if (fw > 0.5) self.fill(C.blue).d.roundedRect(M, by, Math.max(fw, 3.5), 3.5, 1.75, 1.75, 'F');
      self.y += rh;
    });
    this.need(30);
    this.stroke(C.ink); d.setLineWidth(1); d.line(M, this.y + 2, W - M, this.y + 2);
    this.font('Display', 'extrabold', 11, C.ink); d.text(totalLabel, M, this.y + 19);
    d.text(String(total), W - M, this.y + 19, { align: 'right' });
    this.y += 34;
  };

  P.tips = function (list) {
    var d = this.d, self = this;
    if (!list.length) { this.para('No quick wins left in the factors this calculator covers. Your score is already near the top of what these inputs allow.'); return; }
    list.forEach(function (t, i) {
      self.font('Inter', 'normal', 9.8); var ll = self.wrap(clean(t.t), W - 2 * M - 62);
      var h = Math.max(26, ll.length * 13.5 + 12);
      self.need(h + 6);
      var y = self.y;
      self.fill(C.navy).d.roundedRect(M, y, 48, 22, 6, 6, 'F');
      self.font('Inter', 'bold', 10, C.white); d.text('+' + t.g, M + 24, y + 14.8, { align: 'center' });
      self.font('Inter', 'normal', 9.8, C.ink); ll.forEach(function (l, j) { d.text(l, M + 62, y + 14.5 + j * 13.5); });
      y += h;
      if (i < list.length - 1) { self.stroke(C.line); d.setLineWidth(0.6); d.line(M + 62, y + 1, W - M, y + 1); }
      self.y = y + 6;
    });
    this.y += 4;
  };

  P.callout = function (title, text, tone) {
    var d = this.d, self = this, pad = 12, w = W - 2 * M, col = tone === 'amber' ? [C.amber, C.amberSoft] : [C.blue, C.blueSoft];
    this.font('Inter', 'normal', 9.4); var ll = this.wrap(clean(text), w - 2 * pad - 6);
    var h = pad + 12 + ll.length * 13 + pad - 2;
    this.need(h + 8);
    this.fill(col[1]).d.roundedRect(M, this.y, w, h, 6, 6, 'F');
    this.fill(col[0]).d.rect(M, this.y, 3, h, 'F');
    this.font('Inter', 'bold', 9.4, col[0]); d.text(title, M + pad + 4, this.y + pad + 7);
    this.font('Inter', 'normal', 9.4, C.ink); var y = this.y + pad + 22; ll.forEach(function (l) { d.text(l, M + pad + 4, y); y += 13; });
    this.y += h + 10;
  };

  P.links = function (list) {
    var d = this.d, self = this;
    list.forEach(function (l, i) {
      self.font('Inter', 'medium', 9.4); var tl = self.wrap(l[0], W - 2 * M - 22);
      self.font('Inter', 'normal', 7.6); var ul = self.wrap(l[1], W - 2 * M - 22);
      var h = tl.length * 12 + ul.length * 10 + 10;
      self.need(h);
      var y = self.y;
      self.font('Mono', 'normal', 7.6, C.blue); d.text(String(i + 1 < 10 ? '0' + (i + 1) : i + 1), M, y + 9);
      self.font('Inter', 'medium', 9.4, C.ink); tl.forEach(function (t, j) { d.textWithLink(t, M + 22, y + 9 + j * 12, { url: l[1] }); });
      var uy = y + 9 + tl.length * 12;
      self.font('Inter', 'normal', 7.6, C.blue); ul.forEach(function (t, j) { d.textWithLink(t, M + 22, uy + j * 10, { url: l[1] }); });
      self.y += h;
    });
    this.y += 4;
  };

  P.footers = function (left) {
    var n = this.d.getNumberOfPages();
    for (var i = 1; i <= n; i++) {
      this.d.setPage(i);
      this.stroke(C.line); this.d.setLineWidth(0.6); this.d.line(M, H - FOOT + 6, W - M, H - FOOT + 6);
      this.font('Inter', 'normal', 7.4, C.ink3);
      this.d.text('Estimate only, not migration advice. Rules as published on ' + this.dateStr + '. Confirm with the official sources listed.', M, H - FOOT + 20);
      this.font('Mono', 'normal', 7.4, C.ink3);
      this.d.textWithLink(left, M, H - FOOT + 32, { url: 'https://syedcreates.com/pr-points-calculator' });
      this.d.text('Page ' + i + ' of ' + n, W - M, H - FOOT + 32, { align: 'right' });
    }
  };

  function build(o) {
    var doc = new window.jspdf.jsPDF({ unit: 'pt', format: 'a4', compress: true });
    FONTS.forEach(function (f, i) { doc.addFileToVFS(f[0], fontData[i]); doc.addFont(f[0], f[1], f[2]); });
    doc.setProperties({ title: o.title, subject: 'PR points report', author: 'syedcreates.com', creator: 'syedcreates.com PR points calculator' });
    var r = new R(doc);
    var now = new Date();
    r.dateStr = now.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    r.cover({
      kicker: o.kicker, title: o.title,
      meta: (o.name ? 'Prepared for ' + o.name + '. ' : '') + 'Generated on ' + r.dateStr + (o.occupation ? ' for ' + o.occupation : '') + '.',
      score: o.score, scoreLabel: o.scoreLabel, scoreSub: o.scoreSub, status: o.status,
      foot1: 'SYEDCREATES.COM/PR-POINTS-CALCULATOR', foot2: o.rules.toUpperCase(), runHead: o.runHead
    });
    r.recommend(o);
    r.y += 10; r.label(o.routesTitle, C.ink3); r.y += 4;
    r.routes(o.routes);
    if (o.cats && o.cats.length) r.chips('Category draws you may match', o.cats);
    var tl = o.tips || [];
    r.keep(70 + Math.min(2, Math.max(1, tl.length)) * 40);
    r.section('Fastest ways to add points', 'Each line is worked out from your answers. The number is how many points it would add on its own.');
    r.tips(tl);
    if (o.warn) r.callout('Timing note', o.warn, 'amber');
    r.keep(110 + o.parts.length * 31);
    r.section('Points breakdown', o.breakdownSub);
    r.bars(o.parts, o.score, o.totalLabel);
    if (o.context) r.callout('Where the cut-offs are', o.context, 'blue');
    r.keep(70 + Math.min(3, (o.links || []).length) * 36);
    r.section('Official sources', 'Always check your score and the current rules on the government sites before you lodge.');
    r.links(o.links || []);
    r.footers('syedcreates.com/pr-points-calculator');
    return doc;
  }

  function save(o) {
    return ready().then(function () {
      var doc = build(o);
      var stamp = new Date().toISOString().slice(0, 10);
      doc.save(o.file + '-' + stamp + '.pdf');
    });
  }
  window.PRReportPDF = { ready: ready, build: build, save: save };
})();
