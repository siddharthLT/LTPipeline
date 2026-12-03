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
    if (!first) root.querySelector('.gd-stepper').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    first = false;
  }
  root.addEventListener('demo:step', function (e) { update(e.detail.step); });
  var h = Number(location.hash.slice(1)); if (h > 1 && h <= total) update(h);
  prev.addEventListener('click', function () { window.demoGoto(current - 1); });
  next.addEventListener('click', function () { window.demoGoto(current + 1); });
})();
