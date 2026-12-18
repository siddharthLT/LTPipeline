// Org chart on the account page: draws a line from each person to their manager over the grid, follows a card's lines on hover, and edits a person's tag, column and manager.
(function () {
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
  document.querySelectorAll('[data-org]').forEach(function (org) {
    var grid = org.querySelector('[data-og]');
    var svg = org.querySelector('[data-og-lines-svg]');
    var NS = 'http://www.w3.org/2000/svg';
    function rel(el, g) {
      var r = el.getBoundingClientRect();
      return { l: r.left - g.left, t: r.top - g.top, r: r.right - g.left, b: r.bottom - g.top, cx: (r.left + r.right) / 2 - g.left, cy: (r.top + r.bottom) / 2 - g.top };
    }
    // A polyline through the points with rounded corners.
    function rounded(pts, r) {
      var d = 'M' + pts[0][0] + ' ' + pts[0][1];
      for (var i = 1; i < pts.length - 1; i++) {
        var a = pts[i - 1], b = pts[i], c = pts[i + 1];
        var l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]);
        var rr = Math.min(r, l1 / 2, l2 / 2);
        if (rr < 1) { d += ' L' + b[0] + ' ' + b[1]; continue; }
        var p1 = [b[0] + (a[0] - b[0]) / l1 * rr, b[1] + (a[1] - b[1]) / l1 * rr], p2 = [b[0] + (c[0] - b[0]) / l2 * rr, b[1] + (c[1] - b[1]) / l2 * rr];
        d += ' L' + p1[0] + ' ' + p1[1] + ' Q' + b[0] + ' ' + b[1] + ' ' + p2[0] + ' ' + p2[1];
      }
      var e = pts[pts.length - 1];
      return d + ' L' + e[0] + ' ' + e[1];
    }
    // One line from each manager's card to the person's card: down when the person sits below, sideways when they share a band.
    function draw() {
      if (!grid || !svg) return;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (grid.classList.contains('no-lines') || org.clientWidth <= 820) return;
      var g = grid.getBoundingClientRect();
      var cards = {};
      grid.querySelectorAll('[data-og-card]').forEach(function (c) { cards[c.dataset.key] = c; });
      grid.querySelectorAll('[data-og-card]').forEach(function (c) {
        var boss = cards[c.dataset.boss];
        if (!boss || boss === c) return;
        var m = rel(boss, g), p = rel(c, g), mc = rel(boss.closest('.og__cell'), g), pts, x2, y2;
        var sameCell = boss.closest('.og__cell') === c.closest('.og__cell');
        if (p.t >= m.b - 1 || m.t >= p.b - 1) {
          // Below (or above) the manager: leave the manager's bottom (top), run along the gap under their cell, then down the margin beside the person and in to their left edge.
          var down = p.t >= m.b - 1, lane = p.l - 4, yc = sameCell ? (down ? m.b + 4 : m.t - 4) : (down ? mc.b + 3 : mc.t - 3);
          x2 = p.l; y2 = p.cy;
          pts = [[m.cx, down ? m.b : m.t], [m.cx, yc], [lane, yc], [lane, y2], [x2, y2]];
        } else {
          // Side by side: out of the manager's side, then down the margin beside the person.
          var right = p.cx > m.cx, lane2 = right ? p.l - 4 : p.r + 4;
          x2 = right ? p.l : p.r; y2 = p.cy;
          pts = [[right ? m.r : m.l, m.cy], [lane2, m.cy], [lane2, y2], [x2, y2]];
        }
        var d = rounded(pts, 7);
        var tone = getComputedStyle(boss).getPropertyValue('--tone') || '#035F62';
        var path = document.createElementNS(NS, 'path');
        path.setAttribute('d', d); path.setAttribute('class', 'og__line'); path.style.stroke = tone;
        path.dataset.from = boss.dataset.key; path.dataset.to = c.dataset.key;
        var dot = document.createElementNS(NS, 'circle');
        dot.setAttribute('cx', x2); dot.setAttribute('cy', y2); dot.setAttribute('r', 3); dot.setAttribute('class', 'og__dot'); dot.style.fill = tone;
        dot.dataset.from = boss.dataset.key; dot.dataset.to = c.dataset.key;
        svg.appendChild(path); svg.appendChild(dot);
      });
    }
    function follow(card, on) {
      grid.classList.toggle('is-hovering', on);
      grid.querySelectorAll('.is-hot').forEach(function (n) { n.classList.remove('is-hot'); });
      grid.querySelectorAll('.is-linked').forEach(function (n) { n.classList.remove('is-linked'); });
      if (!on) return;
      var key = card.dataset.key;
      card.classList.add('is-linked');
      svg.querySelectorAll('[data-from="' + key + '"], [data-to="' + key + '"]').forEach(function (n) {
        n.classList.add('is-hot');
        var other = grid.querySelector('[data-og-card][data-key="' + (n.dataset.from === key ? n.dataset.to : n.dataset.from) + '"]');
        if (other) other.classList.add('is-linked');
      });
    }
    if (grid && svg) {
      grid.querySelectorAll('[data-og-card]').forEach(function (card) {
        card.addEventListener('mouseenter', function () { follow(card, true); });
        card.addEventListener('mouseleave', function () { follow(card, false); });
        card.addEventListener('focusin', function () { follow(card, true); });
        card.addEventListener('focusout', function () { follow(card, false); });
      });
      var toggle = org.querySelector('[data-og-lines]');
      if (toggle) toggle.addEventListener('click', function () {
        var on = toggle.getAttribute('aria-pressed') !== 'true';
        toggle.setAttribute('aria-pressed', on ? 'true' : 'false');
        grid.classList.toggle('no-lines', !on);
        draw();
      });
      if (window.ResizeObserver) new ResizeObserver(draw).observe(grid); else window.addEventListener('resize', draw);
      window.addEventListener('load', draw);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
      document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('.acct-tab, [data-acct-tab], [role=tab]')) setTimeout(draw, 60); });
      draw();
    }

    var dlg = org.querySelector('[data-og-dialog]');
    if (!dlg) return;
    var form = dlg.querySelector('[data-og-form]');
    var err = dlg.querySelector('[data-og-error]');
    var reset = dlg.querySelector('[data-og-reset]');
    function say(msg) { err.textContent = msg || ''; err.hidden = !msg; }
    function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
    function send(extra) {
      var body = new FormData(form);
      Object.keys(extra || {}).forEach(function (k) { body.set(k, extra[k]); });
      return fetch(org.getAttribute('data-tag-url'), { method: 'POST', body: body, credentials: 'same-origin', headers: { 'X-CSRFToken': csrf, 'X-Requested-With': 'fetch' } })
        .then(function (r) { return r.json().catch(function () { return { ok: false, error: 'Could not save. Try again.' }; }); })
        .then(function (d) {
          if (d.ok) { location.hash = '#org-chart'; location.reload(); } else { say(d.error || 'Could not save.'); }
        })
        .catch(function () { say('Could not reach the server. Try again.'); });
    }
    org.querySelectorAll('[data-og-edit]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var card = btn.closest('[data-og-card]');
        form.elements.key.value = card.dataset.key;
        form.elements.role.value = card.dataset.role;
        form.elements.lane.value = card.dataset.lane;
        form.elements.reports_to.value = card.dataset.boss || '';
        Array.prototype.forEach.call(form.elements.reports_to.options, function (o) { o.hidden = o.disabled = (o.value === card.dataset.key); });
        dlg.querySelector('[data-og-title]').textContent = 'Edit ' + card.dataset.name;
        reset.removeAttribute('data-armed'); reset.textContent = 'Reset to AI';
        say('');
        if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
        form.elements.role.focus();
      });
    });
    form.addEventListener('submit', function (e) { e.preventDefault(); say(''); send(); });
    dlg.querySelector('[data-og-cancel]').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    reset.addEventListener('click', function () {
      if (reset.getAttribute('data-armed') !== 'true') { reset.setAttribute('data-armed', 'true'); reset.textContent = 'Click again to confirm'; return; }
      send({ action: 'reset' });
    });
  });
})();
