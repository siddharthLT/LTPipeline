// Account page: the sections are tabs. The address keeps the tab (#t-meetings) and any section inside it (#next-actions),
// so links, reloads after an edit and back/forward all land in the right place. Without JavaScript every section just shows.
(function () {
  var root = document.querySelector('[data-acct]');
  if (!root) return;
  var bar = root.querySelector('[data-acct-tabs]');
  var tabs = Array.prototype.slice.call(root.querySelectorAll('[data-acct-tab]'));
  var panels = Array.prototype.slice.call(root.querySelectorAll('[data-acct-panel]'));
  var keys = panels.map(function (p) { return p.dataset.acctPanel; });

  // Where the 12-step strip scrolls sideways (phones), start it at the step that is next.
  var strip = root.querySelector('.tstrip'), next = strip && strip.querySelector('.is-next');
  function alignStrip() {
    if (strip && next && strip.scrollWidth > strip.clientWidth) strip.scrollLeft = Math.max(next.offsetLeft - strip.offsetLeft - 16, 0);
  }

  function show(key) {
    if (keys.indexOf(key) < 0) key = keys[0];
    panels.forEach(function (p) { p.hidden = p.dataset.acctPanel !== key; });
    tabs.forEach(function (t) {
      var on = t.dataset.acctTab === key;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      if (on && bar.scrollWidth > bar.clientWidth) bar.scrollTo({ left: t.offsetLeft - 24, behavior: 'smooth' });
    });
    if (key === 'overview') alignStrip();
    return key;
  }

  // The tab a hash points at: #t-meetings is a tab; any other id is a section inside one.
  function fromHash(scroll) {
    var h = decodeURIComponent(location.hash.slice(1));
    if (!h) { show(keys[0]); return; }
    if (h.indexOf('t-') === 0 && keys.indexOf(h.slice(2)) >= 0) { show(h.slice(2)); return; }
    var el = document.getElementById(h), panel = el && el.closest('[data-acct-panel]');
    if (!panel) { show(keys[0]); return; }
    show(panel.dataset.acctPanel);
    if (scroll) requestAnimationFrame(function () { el.scrollIntoView({ block: 'start' }); });
  }

  tabs.forEach(function (t) {
    t.addEventListener('click', function (e) {
      e.preventDefault();
      var key = show(t.dataset.acctTab);
      history.replaceState(null, '', '#t-' + key);
      // Land at the top of the new tab, not wherever the last one was scrolled to.
      var stuck = parseFloat(getComputedStyle(bar).top) || 0;
      var y = root.getBoundingClientRect().top + window.scrollY - stuck;
      if (window.scrollY > y) window.scrollTo(0, y);
    });
    t.addEventListener('keydown', function (e) {
      var i = tabs.indexOf(t), n = null;
      if (e.key === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
      else if (e.key === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === 'Home') n = tabs[0];
      else if (e.key === 'End') n = tabs[tabs.length - 1];
      if (n) { e.preventDefault(); n.focus(); n.click(); }
    });
  });

  window.addEventListener('hashchange', function () { fromHash(true); });
  fromHash(true);

})();
