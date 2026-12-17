// Org chart on the account page: filter by function, collapse a level, click a card to open it.
(function () {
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
    var chips = org.querySelectorAll('[data-org-filter]');
    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var key = chip.getAttribute('data-org-filter');
        chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
        org.querySelectorAll('[data-org-lane]').forEach(function (lane) {
          lane.classList.toggle('is-dim', key !== 'all' && lane.getAttribute('data-org-lane') !== key);
        });
        org.querySelectorAll('[data-org-fn]').forEach(function (card) {
          card.classList.toggle('is-faded', key !== 'all' && card.getAttribute('data-org-fn') !== key);
        });
        org.querySelectorAll('[data-org-tier]').forEach(function (tier) {
          var any = tier.querySelector('[data-org-lane]:not(.is-dim)');
          tier.style.display = any ? '' : 'none';
        });
      });
    });
    org.querySelectorAll('[data-org-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var tier = btn.closest('[data-org-tier]');
        var collapsed = tier.classList.toggle('is-collapsed');
        btn.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
      });
    });
    org.querySelectorAll('[data-org-card]').forEach(function (card) {
      function flip(e) {
        if (e.target.closest('a') || e.target.closest('[data-org-fold]')) return;
        var open = card.classList.toggle('is-open');
        card.setAttribute('aria-expanded', open ? 'true' : 'false');
      }
      card.addEventListener('click', flip);
      card.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(e); } });
    });
  });
})();
