// Feature track: switching views, filtering, and the Add / Edit dialog.
(function () {
  var root = document.querySelector('[data-features]');
  if (!root) return;
  var data = JSON.parse(document.getElementById('ft-data').textContent);
  var dlg = document.getElementById('feature-dialog'), form = dlg.querySelector('[data-ft-form]');
  var VIEWS = ['board', 'table', 'goals', 'map', 'timeline'];

  // ---- views ----
  function show(view) {
    if (VIEWS.indexOf(view) < 0) view = 'board';
    root.querySelectorAll('[data-ft-section]').forEach(function (s) { s.hidden = s.dataset.ftSection !== view || (s.dataset.ftSection === 'board' && !!root.querySelector('[data-ft-empty]')); });
    root.querySelectorAll('[data-ft-view]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.ftView === view); });
    root.querySelector('[data-ft-filters]').hidden = view !== 'board' && view !== 'table';
    try { localStorage.setItem('ft-view', view); } catch (e) { /* private mode */ }
    history.replaceState(null, '', '#' + view);
  }
  root.querySelectorAll('[data-ft-view]').forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.ftView); }); });

  // ---- filters (board and table) ----
  var filters = {};
  var items = Array.from(root.querySelectorAll('.ft-item'));
  function apply() {
    var shown = {}, board = 0;
    items.forEach(function (el) {
      var ok = (!filters.priority || el.dataset.priority === filters.priority) && (!filters.status || el.dataset.status === filters.status) &&
        (!filters.area || el.dataset.area === filters.area) && (!filters.goal || el.dataset.goals.split(',').indexOf(filters.goal) >= 0) &&
        (!filters.text || el.dataset.text.indexOf(filters.text) >= 0);
      el.hidden = !ok;
      if (ok && el.tagName === 'ARTICLE') { shown[el.dataset.status] = (shown[el.dataset.status] || 0) + 1; board++; }
    });
    root.querySelectorAll('[data-ft-col-count]').forEach(function (n) { n.textContent = shown[n.dataset.ftColCount] || 0; });
    var clear = root.querySelector('[data-ft-clear]');
    if (clear) clear.hidden = !Object.keys(filters).some(function (k) { return filters[k]; });
    var c = root.querySelector('[data-ft-count]');
    if (c) c.textContent = board + ' of ' + total + ' features';
  }
  var total = Object.keys(data).length;
  var clearBtn = root.querySelector('[data-ft-clear]');
  if (clearBtn) clearBtn.addEventListener('click', function () {
    filters = {};
    root.querySelectorAll('[data-ft-filter]').forEach(function (el) { el.value = ''; });
    apply();
  });
  root.querySelectorAll('[data-ft-filter]').forEach(function (el) {
    el.addEventListener('input', function () {
      filters[el.dataset.ftFilter] = el.dataset.ftFilter === 'text' ? el.value.trim().toLowerCase() : el.value;
      apply();
    });
  });

  // ---- dialog ----
  var tabs = Array.from(dlg.querySelectorAll('[data-ft-tab]')), panels = Array.from(dlg.querySelectorAll('[data-ft-panel]'));
  var body = dlg.querySelector('.ft-body');
  function tab(name) {
    var current = tabs.filter(function (t) { return t.dataset.ftTab === name && !t.hidden; })[0] ? name : 'basics';
    tabs.forEach(function (t) { t.setAttribute('aria-pressed', t.dataset.ftTab === current); t.setAttribute('aria-selected', t.dataset.ftTab === current); });
    panels.forEach(function (p) { p.hidden = p.dataset.ftPanel !== current; });
    body.scrollTop = 0;
    var d = dlg.querySelector('[data-ft-delete]');
    if (d && d.dataset.armed) { d.dataset.armed = ''; d.textContent = 'Delete'; }
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { tab(t.dataset.ftTab); }); });

  // Searchable checkbox lists (JTBD, Requirement from): typing narrows the list, ticks are kept, and the count shows how many are picked.
  var pickerEls = Array.from(dlg.querySelectorAll('[data-ft-picker]'));
  function pickers() {
    pickerEls.forEach(function (p) {
      var q = p.querySelector('[data-ft-picker-search]').value.trim().toLowerCase(), any = false;
      p.querySelectorAll('[data-ft-picker-item]').forEach(function (l) {
        var ok = !q || l.dataset.ftPickerItem.indexOf(q) >= 0;
        l.hidden = !ok; if (ok) any = true;
      });
      p.querySelector('.ft-picker__none').hidden = any;
      var n = p.querySelectorAll('input:checked').length;
      p.querySelector('[data-ft-picked]').textContent = n ? n + ' selected' : '';
    });
  }
  pickerEls.forEach(function (p) {
    p.querySelector('[data-ft-picker-search]').addEventListener('keydown', function (e) { if (e.key === 'Enter') e.preventDefault(); });
  });
  form.addEventListener('input', pickers);
  form.addEventListener('change', pickers);

  function field(name) { return form.elements[name]; }
  var LEVEL = { high: 3, medium: 2, low: 1 };
  function conditions() {
    var live = field('status').value === 'live', blocked = field('blocked').checked, newArea = field('area').value === '__new__';
    dlg.querySelectorAll('[data-ft-cond]').forEach(function (el) {
      var on = { live: live, blocked: blocked, new_area: newArea }[el.dataset.ftCond];
      el.hidden = !on;
    });
    if (!live && dlg.querySelector('[data-ft-panel="after"]:not([hidden])')) tab('basics');
  }
  function score() {
    var reach = Number(field('reach').value), effort = Number(field('effort_days').value);
    var i = LEVEL[field('impact').value], c = LEVEL[field('confidence').value];
    var out = dlg.querySelector('[data-ft-score]'), badge = dlg.querySelector('[data-ft-score-tab]');
    if (reach && i && c && effort > 0) {
      var s = (Math.round(reach / 100 * i * c / effort * 10) / 10).toFixed(1);
      out.textContent = s; badge.textContent = s;
    } else {
      out.textContent = '–'; badge.textContent = '';
    }
  }
  form.addEventListener('input', function () { conditions(); score(); });
  form.addEventListener('change', function () { conditions(); score(); });

  function fill(f) {
    form.reset();
    form.elements.id.value = f ? f.id : '';
    form.querySelectorAll('.field-error').forEach(function (e) { e.remove(); });
    form.querySelectorAll('[aria-invalid]').forEach(function (e) { e.removeAttribute('aria-invalid'); });
    if (f) {
      Object.keys(f).forEach(function (k) {
        var el = form.elements[k];
        if (!el || k === 'id' || k === 'goals' || k === 'jtbds' || k === 'requested_by') return;
        if (el.type === 'checkbox') el.checked = !!f[k]; else el.value = f[k] === null ? '' : f[k];
      });
      ['goals', 'jtbds', 'requested_by'].forEach(function (name) {
        form.querySelectorAll('input[name="' + name + '"]').forEach(function (c) { c.checked = f[name].indexOf(Number(c.value)) >= 0; });
      });
    }
    pickers();
    dlg.querySelector('[data-ft-title]').textContent = f ? 'Edit feature' : 'Add feature';
    dlg.querySelector('[data-ft-submit]').textContent = f ? 'Save changes' : 'Add feature';
    var del = dlg.querySelector('[data-ft-delete]');
    del.hidden = !f; del.textContent = 'Delete'; del.dataset.armed = '';
    del.formAction = f ? dlg.dataset.ftDeleteUrl.replace(/0\/delete\/$/, f.id + '/delete/') : '';
    conditions(); score(); tab('basics');
  }
  function open(f) {
    fill(f);
    if (!dlg.open) dlg.showModal();
    form.elements.title.focus();
  }
  root.querySelectorAll('[data-ft-add]').forEach(function (b) { b.addEventListener('click', function () { open(null); }); });
  root.addEventListener('click', function (e) {
    var el = e.target.closest('.ft-item, [data-ft-open]');
    if (!el) return;
    var f = data[el.dataset.id || el.dataset.ftOpen];
    if (f) open(f);
  });
  root.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('.ft-item')) { e.preventDefault(); e.target.click(); }
  });
  // Deleting takes two clicks.
  dlg.querySelector('[data-ft-delete]').addEventListener('click', function (e) {
    var b = e.currentTarget;
    if (b.dataset.armed) return;
    e.preventDefault();
    b.dataset.armed = '1'; b.textContent = 'Click again to delete';
  });
  // Required fields are checked in the browser first, so the person lands on the tab that needs them.
  form.addEventListener('submit', function (e) {
    if (e.submitter && e.submitter.hasAttribute('data-ft-delete')) { setTimeout(function () { if (dlg.open) dlg.close(); }, 0); return; }
    var needed = ['title', 'area', 'priority', 'status'];
    if (field('area').value === '__new__') needed.push('new_area');
    var missing = needed.filter(function (n) { return !field(n).value.trim(); });
    if (!missing.length) {
      // A modal sits above everything, the page loader included, so step it aside while the save or delete goes through.
      setTimeout(function () { if (dlg.open) dlg.close(); }, 0);
      return;
    }
    e.preventDefault();
    tab('basics');
    missing.forEach(function (n) {
      var el = field(n);
      el.setAttribute('aria-invalid', 'true');
      if (!el.parentNode.querySelector('.field-error')) {
        var p = document.createElement('p'); p.className = 'field-error'; p.textContent = 'This field is required.'; el.parentNode.appendChild(p);
      }
    });
    field(missing[0]).focus();
  });

  // A save that came back with errors: land on the first tab that has one.
  if (dlg.hasAttribute('data-open-on-load')) {
    var edit = form.elements.id.value ? data[form.elements.id.value] : null;
    dlg.querySelector('[data-ft-title]').textContent = edit ? 'Edit feature' : 'Add feature';
    dlg.querySelector('[data-ft-submit]').textContent = edit ? 'Save changes' : 'Add feature';
    var del0 = dlg.querySelector('[data-ft-delete]');
    if (edit) { del0.hidden = false; del0.formAction = dlg.dataset.ftDeleteUrl.replace(/0\/delete\/$/, edit.id + '/delete/'); }
    conditions(); score(); pickers();
    var bad = dlg.querySelector('.field-error');
    tab(bad ? bad.closest('[data-ft-panel]').dataset.ftPanel : 'basics');
  } else {
    tab('basics');
  }

  var first = location.hash.slice(1);
  if (VIEWS.indexOf(first) < 0) { try { first = localStorage.getItem('ft-view'); } catch (e) { first = ''; } }
  show(first);
  apply();
})();
