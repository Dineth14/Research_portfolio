// Small progressive enhancements. Every page works without this file:
// the tables and static paper figures carry all of the content.
(function () {
  'use strict';
  var doc = document;
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); };

  // ---------- copy BibTeX ----------
  $$('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = doc.getElementById(btn.getAttribute('data-copy')).textContent;
      var done = function (ok) {
        btn.textContent = ok ? 'Copied' : 'Text selected';
        if (!ok) { var sel = window.getSelection(), rg = doc.createRange(); rg.selectNodeContents(doc.getElementById(btn.getAttribute('data-copy'))); sel.removeAllRanges(); sel.addRange(rg); }
        setTimeout(function () { btn.textContent = 'Copy'; }, 1800);
      };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      else done(false);
    });
    btn.setAttribute('aria-live', 'polite');
  });

  var checked = function (root, name) { var el = root.querySelector('input[name="' + name + '"]:checked'); return el && el.value; };

  // ---------- change-detection viewer (MambaRefine-CD) ----------
  $$('[data-cd-viewer]').forEach(function (v) {
    var base = v.getAttribute('data-base');
    var t1 = v.querySelector('[data-role=t1]'), t2 = v.querySelector('[data-role=t2]');
    var layer = v.querySelector('[data-role=layer]'), cap = v.querySelector('[data-role=layer-cap]');
    var frame = v.querySelector('[data-role=swipe]'), range = v.querySelector('[data-role=split]');
    var names = { gt: 'Ground truth', baseline: 'Baseline prediction', ours: 'MambaRefine-CD prediction', error: 'Error map of the MambaRefine-CD prediction', boundary: 'Ground-truth and predicted boundaries over T2' };
    var update = function () {
      var s = checked(v, 'cd-sample'), l = checked(v, 'cd-layer');
      var label = s.replace('dsifn-', 'DSIFN-CD example ').replace('whu-', 'WHU-CD example ');
      t1.src = base + s + '-t1.webp'; t1.alt = label + ', image before the change (T1)';
      t2.src = base + s + '-t2.webp'; t2.alt = label + ', image after the change (T2)';
      layer.src = base + s + '-' + l + '.webp'; layer.alt = label + ': ' + names[l];
      layer.classList.toggle('mask', l !== 'boundary');
      cap.textContent = names[l];
    };
    var split = function () { frame.style.setProperty('--split', range.value + '%'); };
    range.addEventListener('input', split);
    split();
    v.addEventListener('change', function (e) { if (e.target.type === 'radio') update(); });
    update();
  });

  // ---------- Potsdam prediction viewer (SSM benchmark) ----------
  $$('[data-seg-viewer]').forEach(function (v) {
    var base = v.getAttribute('data-base');
    var model = v.querySelector('select'), opacity = v.querySelector('[data-role=opacity]');
    var update = function () {
      var s = checked(v, 'seg-sample'), m = model.value, mName = model.options[model.selectedIndex].text;
      $$('[data-role=image]', v).forEach(function (img) { img.src = base + s + '/image.webp'; });
      var gt = v.querySelector('[data-role=gt]'), pred = v.querySelector('[data-role=pred]');
      gt.src = base + s + '/gt.webp'; gt.alt = 'Ground-truth labels for Potsdam ' + s.replace('sample_', 'tile ');
      pred.src = base + s + '/' + m + '.webp'; pred.alt = mName + ' prediction for Potsdam ' + s.replace('sample_', 'tile ');
      v.querySelector('[data-role=pred-cap]').textContent = mName + ' prediction';
    };
    opacity.addEventListener('input', function () { v.style.setProperty('--mask-opacity', opacity.value / 100); });
    v.addEventListener('change', function (e) { if (e.target.type === 'radio' || e.target === model) update(); });
    update();
  });

  // ---------- charts drawn from the HTML results tables ----------
  var NS = 'http://www.w3.org/2000/svg';
  var el = function (tag, attrs, parent) {
    var n = doc.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  };
  var text = function (parent, x, y, str, attrs) { var t = el('text', Object.assign({ x: x, y: y }, attrs || {}), parent); t.textContent = str; return t; };
  var ticks = function (lo, hi, n) {
    var step = Math.pow(10, Math.floor(Math.log10((hi - lo) / n))), err = (hi - lo) / n / step;
    step *= err >= 5 ? 10 : err >= 2 ? 5 : err >= 1.5 ? 2 : 1;
    var out = []; for (var t = Math.ceil(lo / step) * step; t <= hi + 1e-9; t += step) out.push(+t.toFixed(6));
    return out;
  };
  var FAMILY = {
    vmamba: { color: '#f47230', shape: 'square', name: 'VMamba' },
    mambavision: { color: '#257de0', shape: 'circle', name: 'MambaVision' },
    spatialmamba: { color: '#00b894', shape: 'triangle', name: 'Spatial-Mamba' },
    cnn: { color: '#636970', shape: 'diamond', name: 'CNN reference' },
    transformer: { color: '#636970', shape: 'diamond', name: 'Transformer reference' }
  };
  var marker = function (g, shape, x, y, color, hollow) {
    var a = { fill: hollow ? '#fff' : color, stroke: hollow ? color : '#fff', 'stroke-width': 2 };
    if (shape === 'circle') return el('circle', Object.assign({ cx: x, cy: y, r: 5.5 }, a), g);
    if (shape === 'square') return el('rect', Object.assign({ x: x - 5, y: y - 5, width: 10, height: 10, rx: 1 }, a), g);
    if (shape === 'triangle') return el('path', Object.assign({ d: 'M' + x + ' ' + (y - 6.5) + 'L' + (x + 6.5) + ' ' + (y + 5) + 'L' + (x - 6.5) + ' ' + (y + 5) + 'Z' }, a), g);
    return el('path', Object.assign({ d: 'M' + x + ' ' + (y - 6.5) + 'L' + (x + 6.5) + ' ' + y + 'L' + x + ' ' + (y + 6.5) + 'L' + (x - 6.5) + ' ' + y + 'Z' }, a), g);
  };

  var tip = doc.createElement('div');
  tip.className = 'chart-tip'; tip.hidden = true; tip.setAttribute('aria-hidden', 'true');
  doc.body.appendChild(tip);
  var showTip = function (node, lines) {
    tip.textContent = '';
    lines.forEach(function (l, i) { var p = doc.createElement(i ? 'div' : 'strong'); p.textContent = l; tip.appendChild(p); });
    tip.hidden = false;
    var r = node.getBoundingClientRect();
    tip.style.left = Math.min(window.scrollX + r.left + r.width / 2 + 12, window.scrollX + doc.documentElement.clientWidth - tip.offsetWidth - 8) + 'px';
    tip.style.top = (window.scrollY + r.top - tip.offsetHeight - 8) + 'px';
  };
  var hideTip = function () { tip.hidden = true; };
  var hover = function (node, lines) {
    node.setAttribute('tabindex', '0');
    node.setAttribute('role', 'img');
    node.setAttribute('aria-label', lines.join(', '));
    node.addEventListener('pointerenter', function () { showTip(node, lines); });
    node.addEventListener('focus', function () { showTip(node, lines); });
    node.addEventListener('pointerleave', hideTip);
    node.addEventListener('blur', hideTip);
  };

  // Read a results table: columns are named by data-key on <th>, rows carry data-family / data-short.
  var readTable = function (table) {
    var keys = $$('thead tr:last-child th', table).map(function (th) { return th.getAttribute('data-key'); });
    return $$('tbody tr', table).map(function (tr) {
      var row = { family: tr.getAttribute('data-family'), short: tr.getAttribute('data-short'), label: tr.getAttribute('data-label') };
      $$('td, th', tr).forEach(function (td, i) { if (keys[i]) row[keys[i]] = keys[i] === 'name' ? td.textContent.trim() : parseFloat(td.textContent); row['$' + keys[i]] = td.textContent.trim(); });
      return row;
    });
  };

  // Scatter: accuracy against a cost measure (SSM benchmark, Table I).
  $$('[data-scatter]').forEach(function (box) {
    var rows = readTable(doc.getElementById(box.getAttribute('data-scatter')));
    var xSel = box.querySelector('[data-role=x]'), ySel = box.querySelector('[data-role=y]');
    var svgBox = box.querySelector('.chart');
    var draw = function () {
      var xk = xSel.value, yk = ySel.value;
      var xl = xSel.options[xSel.selectedIndex].text, yl = ySel.options[ySel.selectedIndex].text;
      var W = 720, H = 420, m = { l: 56, r: 24, t: 16, b: 52 };
      var xs = rows.map(function (r) { return r[xk]; }), ys = rows.map(function (r) { return r[yk]; });
      var xmin = 0, xmax = Math.max.apply(null, xs) * 1.08;
      var ymin = Math.floor(Math.min.apply(null, ys) - 2), ymax = Math.ceil(Math.max.apply(null, ys) + 1.5);
      var X = function (v) { return m.l + (v - xmin) / (xmax - xmin) * (W - m.l - m.r); };
      var Y = function (v) { return H - m.b - (v - ymin) / (ymax - ymin) * (H - m.t - m.b); };
      svgBox.textContent = '';
      var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'group', 'aria-label': yl + ' against ' + xl + ' for every backbone in Table I' }, svgBox);
      var grid = el('g', { class: 'grid' }, svg), axis = el('g', { class: 'axis' }, svg);
      ticks(ymin, ymax, 5).forEach(function (t) {
        el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t) }, grid);
        text(axis, m.l - 8, Y(t) + 4, t, { 'text-anchor': 'end' });
      });
      ticks(xmin, xmax, 6).forEach(function (t) {
        el('line', { x1: X(t), x2: X(t), y1: H - m.b, y2: H - m.b + 4 }, axis);
        text(axis, X(t), H - m.b + 18, t, { 'text-anchor': 'middle' });
      });
      el('line', { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b }, axis);
      text(svg, (m.l + W - m.r) / 2, H - 10, xl, { class: 'axis-title', 'text-anchor': 'middle' });
      text(svg, -(m.t + H - m.b) / 2, 16, yl, { class: 'axis-title', 'text-anchor': 'middle', transform: 'rotate(-90)' });
      // connect models of one family in table order (increasing size)
      ['vmamba', 'mambavision', 'spatialmamba'].forEach(function (f) {
        var pts = rows.filter(function (r) { return r.family === f; }).map(function (r) { return X(r[xk]) + ',' + Y(r[yk]); });
        el('polyline', { points: pts.join(' '), fill: 'none', stroke: FAMILY[f].color, 'stroke-width': 1.5, 'stroke-opacity': .55 }, svg);
      });
      rows.forEach(function (r) {
        var f = FAMILY[r.family], g = el('g', { class: 'pt' }, svg), x = X(r[xk]), y = Y(r[yk]);
        el('circle', { cx: x, cy: y, r: 13, fill: 'transparent' }, g);
        marker(g, f.shape, x, y, f.color, !r.short);
        var right = x > W * 0.72;
        text(g, right ? x - 9 : x + 9, y - 7, r.short || r.label, { class: 'pt-label', 'text-anchor': right ? 'end' : 'start' });
        hover(g, [r.name, yl + ': ' + r['$' + yk], xl + ': ' + r['$' + xk]]);
      });
    };
    xSel.addEventListener('change', draw); ySel.addEventListener('change', draw);
    draw();
  });

  // ---------- figure lightbox: <button class="zoom" data-full="..."> inside a <figure> ----------
  var zooms = $$('button.zoom');
  if (zooms.length && window.HTMLDialogElement) {
    var dlg = doc.createElement('dialog');
    dlg.className = 'lightbox';
    dlg.setAttribute('aria-label', 'Enlarged figure');
    dlg.innerHTML = '<img alt=""><div class="lb-bar"><p class="lb-cap"></p>' +
      '<button type="button" data-step="-1">Previous</button><button type="button" data-step="1">Next</button>' +
      '<button type="button" data-close>Close</button></div>';
    doc.body.appendChild(dlg);
    var lbImg = dlg.querySelector('img'), lbCap = dlg.querySelector('.lb-cap'), cur = 0, opener = null;
    var show = function (i) {
      cur = (i + zooms.length) % zooms.length;
      var z = zooms[cur], img = z.querySelector('img'), cap = z.closest('figure') && z.closest('figure').querySelector('figcaption');
      lbImg.src = z.getAttribute('data-full') || img.currentSrc || img.src;
      lbImg.alt = img.alt;
      lbCap.textContent = cap ? cap.textContent.trim() : img.alt;
    };
    $$('[data-step]', dlg).forEach(function (b) { b.hidden = zooms.length < 2; });
    zooms.forEach(function (z, i) {
      z.addEventListener('click', function () { opener = z; show(i); dlg.showModal(); });
    });
    dlg.addEventListener('click', function (e) {
      if (e.target === dlg || e.target.hasAttribute('data-close')) dlg.close();
      else if (e.target.hasAttribute('data-step')) show(cur + Number(e.target.getAttribute('data-step')));
    });
    dlg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') show(cur + 1);
      if (e.key === 'ArrowLeft') show(cur - 1);
    });
    dlg.addEventListener('close', function () { if (opener) opener.focus(); });
  }

})();
