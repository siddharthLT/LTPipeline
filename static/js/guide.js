// Guide: the explanation under each step follows the screen. Uses the demo's step events (demo.js).
(function () {
  var root = document.querySelector('[data-demo][data-keep-scroll]');
  if (!root) return;
  var details = Array.from(root.querySelectorAll('[data-detail]')), btns = Array.from(root.querySelectorAll('[data-step]'));
  var prev = root.querySelector('[data-gd-prev]'), next = root.querySelector('[data-gd-next]'), count = root.querySelector('[data-gd-count]');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, total = btns.length, current = 1, first = true;
  function update(step) {
    current = step;
    details.forEach(function (d) { d.hidden = d.dataset.detail !== String(current); });
    btns.forEach(function (b) { b.classList.toggle('is-done', Number(b.dataset.step) < current); });
    count.textContent = 'Step ' + current + ' of ' + total;
    prev.disabled = current === 1; next.disabled = current === total;
    var d = details[current - 1];
    if (!reduce && d && !first) d.animate([{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: 'ease-out' });
    first = false;
  }
  root.addEventListener('demo:step', function (e) { update(e.detail.step); });
  var h = Number(location.hash.slice(1)); if (h > 1 && h <= total) update(h);
  prev.addEventListener('click', function () { window.demoGoto(current - 1); });
  next.addEventListener('click', function () { window.demoGoto(current + 1); });
})();

// Markers: minimal hands that point at the parts of a screen worth knowing about, each with a small note on what it is.
(function () {
  var root = document.querySelector('[data-demo][data-keep-scroll]'), data = document.getElementById('gd-hints');
  if (!root || !data) return;
  var marks = JSON.parse(data.textContent), screen = root.querySelector('.gd-screen'), stage = root.querySelector('.demo-stage');
  var UNUSED = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 14a8 8 0 0 1-8 8"/><path d="M18 11v-1a2 2 0 0 0-2-2a2 2 0 0 0-2 2"/><path d="M14 10V9a2 2 0 0 0-2-2a2 2 0 0 0-2 2v1"/><path d="M10 9.5V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v10"/><path d="M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>';
  var shown = [], timers = [], poll = null, token = 0;
  function usable(el) { return el && !el.disabled && el.getClientRects().length > 0; }
  function clear() {
    token++; clearInterval(poll); timers.forEach(clearTimeout); timers = [];
    shown.forEach(function (m) { m.el.remove(); m.targets.forEach(function (t) { t.classList.remove('gd-hl'); }); });
    shown = [];
  }
  function targetsOf(panel, m) {
    var list = Array.from(panel.querySelectorAll(m.sel)).filter(usable);
    if (m.from != null) return list.slice(m.from);
    if (m.to != null) return list.slice(0, m.to);
    var one = list[m.nth || 0];
    return one ? [one] : [];
  }
  function ready(panel, m) {
    if (m.after && !usable(panel.querySelector(m.after))) return null;
    var t = targetsOf(panel, m);
    return t.length ? t : null;
  }
  function boxOf(ts, s) {
    var l = Infinity, tp = Infinity, r = -Infinity, b = -Infinity;
    ts.forEach(function (t) { var q = t.getBoundingClientRect(); l = Math.min(l, q.left); tp = Math.min(tp, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); });
    return { left: l - s.left, top: tp - s.top, right: r - s.left, bottom: b - s.top };
  }
  function layout() {
    var s = screen.getBoundingClientRect(), D = 20, placed = [];
    var boxes = shown.map(function (m) { return boxOf(m.targets, s); });
    shown.forEach(function (m, i) {
      var T = boxes[i], w = T.right - T.left, h = T.bottom - T.top;
      // on the top-right corner of what it explains: just inside a big section, on the corner of a small one
      var x = T.right - (w > 90 ? 14 : 4) - D / 2, y = T.top + (h > 60 ? 14 : 2) - D / 2;
      if (m.at === 'tl') { x = T.left - D / 2 + 2; y = T.top - D / 2 + 2; }
      else if (m.at === 'r') { x = T.right + 4; y = T.top + h / 2 - D / 2; }
      else if (m.at === 'l') { x = T.left - D - 4; y = T.top + h / 2 - D / 2; }
      x = Math.min(Math.max(x, 4), s.width - D - 4); y = Math.min(Math.max(y, 4), s.height - D - 4);
      for (var k = 0; k < 8; k++) {
        var hit = placed.filter(function (o) { return Math.abs(o.x - x) < D + 4 && Math.abs(o.y - y) < D + 4; })[0];
        if (!hit) break;
        y = hit.y + D + 6;
      }
      placed.push({ x: x, y: y });
      m.dot.style.left = x + 'px'; m.dot.style.top = y + 'px';
      // the note opens below-left of the dot, or above it near the bottom, and stays inside the screen
      var nw = m.note.offsetWidth || 200, nh = m.note.offsetHeight || 30;
      var nl = Math.min(Math.max(x + D - nw, 6), s.width - nw - 6), nt = y + D + 6;
      if (nt + nh > s.height - 6) nt = y - nh - 6;
      m.note.style.left = nl + 'px'; m.note.style.top = nt + 'px';
    });
  }
  function add(targets, m) {
    var el = document.createElement('div'); el.className = 'gd-mk';
    el.innerHTML = '<button type="button" class="gd-mk__dot" aria-label="What is this?"><span aria-hidden="true">!</span></button><div class="gd-mk__note" role="tooltip"></div>';
    var note = el.querySelector('.gd-mk__note'), dot = el.querySelector('.gd-mk__dot'); note.textContent = m.msg;
    var item = { el: el, note: note, dot: dot, targets: targets, at: m.at };
    function open() { el.classList.add('is-open'); layout(); targets.forEach(function (t) { t.classList.add('gd-hl'); }); }
    function close() { el.classList.remove('is-open'); targets.forEach(function (t) { t.classList.remove('gd-hl'); }); }
    dot.addEventListener('mouseenter', open); dot.addEventListener('mouseleave', close);
    dot.addEventListener('focus', open); dot.addEventListener('blur', close);
    dot.addEventListener('click', function () { if (el.classList.contains('is-open')) close(); else open(); });
    screen.appendChild(el); shown.push(item); layout();
    requestAnimationFrame(function () { el.classList.add('is-on'); });
  }
  function show(step) {
    clear();
    var list = marks[step - 1] || [], panel = stage.querySelector('[data-step-panel="' + step + '"]');
    if (!list.length || !panel) return;
    var my = token, started = Date.now(), pending = list.map(function (m, i) { return { m: m, i: i, done: false }; });
    poll = setInterval(function () {
      if (my !== token) return;
      var age = Date.now() - started;
      if (age > 60000) { clearInterval(poll); return; }
      pending.forEach(function (p) {
        if (p.done || age < (p.m.delay || 2000)) return;
        var t = ready(panel, p.m);
        if (!t) return;
        p.done = true;
        t[0].scrollIntoView({ block: 'nearest', inline: 'nearest' });
        add(t, p.m);
      });
      if (pending.every(function (p) { return p.done; })) clearInterval(poll);
    }, 300);
  }
  ['pointerdown', 'keydown'].forEach(function (ev) { stage.addEventListener(ev, clear, true); });
  stage.addEventListener('scroll', layout);
  window.addEventListener('resize', layout);
  root.addEventListener('demo:step', function (e) { show(e.detail.step); });
  show(Number(location.hash.slice(1)) || 1);
})();

// Fit the screen: shrink the demo a little more on short windows, so a step never needs scrolling.
(function () {
  var root = document.querySelector('.gd-split[data-demo]');
  if (!root) return;
  var stage = root.querySelector('.gd-screen .demo-stage'), timer = null;
  if (!stage) return;
  function over() {
    // how far the visible step runs past the bottom of the stage (the stage itself never reports it)
    var panel = stage.querySelector('.demo-panel:not([hidden])') || stage, s = stage.getBoundingClientRect(), bottom = s.top;
    panel.querySelectorAll('*').forEach(function (e) { var r = e.getBoundingClientRect(); if (r.height && r.bottom > bottom && !e.closest('.gd-mk, .sr-only, [hidden]')) bottom = r.bottom; });
    return { content: bottom - s.top, room: s.height };
  }
  function fit() {
    if (window.innerWidth <= 1250) { stage.style.zoom = ''; return; }
    var z = parseFloat(stage.style.zoom) || 0.66, guard = 0, o = over();
    while (o.content > o.room + 2 && z > 0.4 && guard++ < 6) {
      z = Math.max(0.4, z * o.room / o.content - 0.005);
      stage.style.zoom = z.toFixed(3);
      o = over();
    }
  }
  function start() {
    stage.style.zoom = '0.66';
    clearInterval(timer);
    var n = 0; fit();
    timer = setInterval(function () { fit(); if (++n > 100) clearInterval(timer); }, 300);
  }
  var pend = null;
  if (window.ResizeObserver) { var ro = new ResizeObserver(function () { clearTimeout(pend); pend = setTimeout(fit, 80); }); stage.querySelectorAll('.demo-panel').forEach(function (p) { ro.observe(p); }); }
  new MutationObserver(function () { clearTimeout(pend); pend = setTimeout(fit, 120); }).observe(stage, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden', 'class', 'style'] });
  root.addEventListener('demo:step', start);
  window.addEventListener('resize', start);
  start();
})();
