// Org chart on the account page: switch between the grid and the reporting lines, fold the tree, open a tree card, and edit a person's tag, column and manager.
(function () {
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
  document.querySelectorAll('[data-org]').forEach(function (org) {
    org.querySelectorAll('[data-org-view]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var view = btn.getAttribute('data-org-view');
        org.querySelectorAll('[data-org-view]').forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        org.querySelectorAll('[data-org-pane]').forEach(function (pane) { pane.hidden = pane.getAttribute('data-org-pane') !== view; });
      });
    });
    org.querySelectorAll('[data-org-fold]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var item = btn.closest('.orgt__item');
        var folded = item.classList.toggle('is-folded');
        btn.setAttribute('aria-expanded', folded ? 'false' : 'true');
      });
    });
    org.querySelectorAll('.org__card[data-org-card]').forEach(function (card) {
      function flip(e) {
        if (e.target.closest('a') || e.target.closest('[data-org-fold]')) return;
        var open = card.classList.toggle('is-open');
        card.setAttribute('aria-expanded', open ? 'true' : 'false');
      }
      card.addEventListener('click', flip);
      card.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(e); } });
    });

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
