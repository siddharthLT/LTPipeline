// "Territory they cover": a dropdown of regions with an "Other" box. The answer stays one piece of text in the hidden
// input ("Europe, Latin America, DACH"), which the page's own save code reads like any other field.
(function () {
  function parts(field) {
    return {
      value: field.querySelector('[data-key="territory"]'),
      boxes: Array.from(field.querySelectorAll('input[type="checkbox"]')),
      other: field.querySelector('[data-territory-other]'),
      dropdown: field.querySelector('details'),
      text: field.querySelector('[data-territory-text]')
    };
  }
  function label(p) {
    p.text.textContent = p.value.value || 'Select regions';
    p.dropdown.toggleAttribute('data-empty', !p.value.value);
    p.dropdown.title = p.value.value;
  }
  // Tick the regions named in the saved text; anything else goes in "Other", so nothing typed before is lost.
  function load(field) {
    var p = parts(field);
    var named = p.value.value.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
    p.boxes.forEach(function (b) { b.checked = named.indexOf(b.value) > -1; });
    p.other.value = named.filter(function (n) { return !p.boxes.some(function (b) { return b.value === n; }); }).join(', ');
    label(p);
  }
  function changed(e) {
    var field = e.target.closest('[data-territory]');
    if (!field) return;
    var p = parts(field);
    if (e.target === p.value) return;
    p.value.value = p.boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; })
      .concat(p.other.value.trim() || []).join(', ');
    label(p);
    p.value.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function closeAll(except) {
    document.querySelectorAll('.ts__terr[open]').forEach(function (d) { if (d !== except) d.open = false; });
  }
  document.addEventListener('input', changed);
  document.addEventListener('click', function (e) {
    closeAll(e.target.closest('.ts__terr'));
    // a deleted last row is emptied in place, so its label has to catch up
    if (e.target.closest('[data-remove-person]')) document.querySelectorAll('[data-territory]').forEach(load);
  });
  // Enter and Escape belong to the dropdown while focus is in it, not to the page around it.
  document.addEventListener('keydown', function (e) {
    var dropdown = e.target.closest && e.target.closest('.ts__terr');
    if (!dropdown || (e.key !== 'Enter' && e.key !== 'Escape')) return;
    e.stopPropagation();
    if (e.key === 'Escape' || e.target.matches('[data-territory-other]')) {
      e.preventDefault();
      dropdown.open = false;
      dropdown.querySelector('summary').focus();
    }
  }, true);
  document.querySelectorAll('[data-territory]').forEach(load);
})();
