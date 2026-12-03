// Demo: choosing a step on the right shows that step in the demo view. #2 in the address opens step 2.
(function () {
  var root = document.querySelector('[data-demo]');
  if (!root) return;
  var steps = Array.from(root.querySelectorAll('[data-step]')), panels = Array.from(root.querySelectorAll('[data-step-panel]'));
  function pick(n) {
    if (!steps.some(function (b) { return b.dataset.step === n; })) n = '1';
    steps.forEach(function (b) { if (b.dataset.step === n) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
    panels.forEach(function (p) { p.hidden = p.dataset.stepPanel !== n; });
    root.dispatchEvent(new CustomEvent('demo:step', { bubbles: true, detail: { step: Number(n) } }));
  }
  steps.forEach(function (b) {
    b.addEventListener('click', function () { pick(b.dataset.step); history.replaceState(null, '', '#' + b.dataset.step); });
  });
  // the button under a screen takes you to the next step
  document.addEventListener('click', function (e) {
    var g = e.target.closest('[data-goto-step]');
    if (!g) return;
    var n = g.dataset.gotoStep;
    if (g.dataset.co !== undefined) window.demoOutreachPick = { co: Number(g.dataset.co), person: Number(g.dataset.person) };  // "Write outreach" on a contact
    pick(n); history.replaceState(null, '', '#' + n);
    window.scrollTo({ top: 0, behavior: window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  pick(location.hash.slice(1) || '1');
})();

// Companies table: companies slide in, three filters narrow them, and a company opens smoothly to its fit assessment.
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  document.querySelectorAll('[data-demo-table]').forEach(function (box) {
    var rows = Array.from(box.querySelectorAll('[data-dt-row]')), sels = Array.from(box.querySelectorAll('[data-dt-filter]'));
    var count = box.querySelector('[data-dt-count]'), none = box.querySelector('[data-dt-none]'), clear = box.querySelector('[data-dt-clear]');
    var noop = { hidden: true };
    none = none || noop; clear = clear || noop;
    function detail(row) { return document.getElementById(row.getAttribute('aria-controls')); }

    // rows rise in one after another, their fit rings pop in just behind
    function rise(list) {
      if (reduce) return;
      list.forEach(function (r, i) {
        var d = i * 70;
        r.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: d, easing: EASE, fill: 'backwards' });
        var ring = r.querySelector('.dt__fit svg');
        if (ring) ring.animate([{ opacity: 0, transform: 'scale(.4) rotate(-120deg)' }, { opacity: 1, transform: 'none' }], { duration: 520, delay: d + 140, easing: EASE, fill: 'backwards' });
      });
    }
    function enter() { rise(rows.filter(function (r) { return !r.hidden; })); }

    function open(row) {
      var d = detail(row), a = d.querySelector('.dt__assess');
      row.setAttribute('aria-expanded', 'true');
      if (d._anim) d._anim.cancel();
      d.hidden = false;
      if (reduce) return;
      var h = a.offsetHeight;
      d._anim = a.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 340, easing: EASE });
      d._anim.onfinish = function () { d._anim = null; };
      d.querySelectorAll('.dt__q').forEach(function (q, i) {
        q.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 90 + i * 45, easing: EASE, fill: 'backwards' });
      });
    }
    function close(row) {
      row.setAttribute('aria-expanded', 'false');
      var d = detail(row);
      if (d.hidden) return;
      if (d._anim) d._anim.cancel();
      if (reduce) { d.hidden = true; return; }
      var a = d.querySelector('.dt__assess');
      d._anim = a.animate([{ height: a.offsetHeight + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 240, easing: EASE });
      d._anim.onfinish = function () { d.hidden = true; d._anim = null; };
    }
    function toggle(row) {
      var wasOpen = row.getAttribute('aria-expanded') === 'true';
      rows.forEach(function (r) { if (r !== row) close(r); });  // one company open at a time
      if (wasOpen) close(row); else open(row);
    }

    function apply() {
      var f = {}; sels.forEach(function (s) { f[s.dataset.dtFilter] = s.value; s.parentNode.classList.toggle('is-set', !!s.value); });
      var shown = 0, appearing = [];
      rows.forEach(function (r) {
        var ok = (!f.geo || r.dataset.geo === f.geo) && (!f.fit || r.dataset.fit === f.fit) && (!f.mod || r.dataset.mods.split('|').indexOf(f.mod) >= 0);
        if (ok && r.hidden) appearing.push(r);
        r.hidden = !ok; if (ok) shown++;
        if (!ok && r.getAttribute('aria-expanded') === 'true') { r.setAttribute('aria-expanded', 'false'); detail(r).hidden = true; }
      });
      rise(appearing);
      count.textContent = shown === rows.length ? rows.length + ' companies' : shown + ' of ' + rows.length + ' companies';
      none.hidden = shown > 0;
      clear.hidden = !sels.some(function (s) { return s.value; });
    }
    sels.forEach(function (s) { s.addEventListener('change', apply); });
    if (clear.addEventListener) clear.addEventListener('click', function () { sels.forEach(function (s) { s.value = ''; }); apply(); });
    rows.forEach(function (r) {
      r.addEventListener('click', function (e) { if (!e.target.closest('input')) toggle(r); });
      r.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target === r) { e.preventDefault(); toggle(r); } });
    });
    var all = box.querySelector('[data-dt-all]');
    if (all) all.addEventListener('change', function () { rows.forEach(function (r) { if (!r.hidden) r.querySelector('.dt__box').checked = all.checked; }); });

    // play the entrance whenever this step comes into view (and once on load, if it is the open step); results reveal it themselves
    document.addEventListener('demo:step', function () { if (!box.closest('[hidden]')) enter(); });
    box.addEventListener('dt:enter', enter);
    if (!box.closest('[hidden]')) enter();
  });
})();

// Step 2: a suggested search is typed out, then "Create Workspace" is pressed and the companies it finds appear.
(function () {
  var root = document.querySelector('[data-ws]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var text = root.querySelector('[data-ws-text]'), go = root.querySelector('[data-ws-go]'), label = root.querySelector('[data-ws-go-label]');
  var prompts = Array.from(root.querySelectorAll('[data-ws-prompt]')), results = root.querySelector('[data-ws-results]');
  var panels = Array.from(root.querySelectorAll('[data-ws-result]'));
  var token = 0, current = -1;
  function sleep(ms, t) { return new Promise(function (res) { setTimeout(function () { res(t === token); }, ms); }); }
  function reset() {
    text.textContent = ''; text.classList.remove('is-typing');
    go.disabled = true; go.classList.remove('is-busy', 'is-press'); label.textContent = 'Create Workspace';
    results.hidden = true; panels.forEach(function (p) { p.hidden = true; });
  }
  function reveal(i) {
    panels.forEach(function (p) { p.hidden = p.dataset.wsResult !== String(i); });
    results.hidden = false;
    var box = panels[i].querySelector('[data-demo-table]');
    if (box) box.dispatchEvent(new CustomEvent('dt:enter'));
    setTimeout(function () { results.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest' }); }, 60);
  }
  async function run(i) {
    var my = ++token; current = i;
    reset();
    prompts.forEach(function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
    var full = prompts[i].dataset.text;
    if (reduce) { text.textContent = full; }
    else {
      text.classList.add('is-typing');
      for (var k = 1; k <= full.length; k++) {
        text.textContent = full.slice(0, k);
        if (!(await sleep(12 + Math.random() * 22, my))) return;
      }
      text.classList.remove('is-typing');
    }
    go.disabled = false;
    if (!reduce) {
      if (!(await sleep(500, my))) return;
      go.classList.add('is-press'); if (!(await sleep(140, my))) return; go.classList.remove('is-press');
      go.classList.add('is-busy'); label.textContent = 'Creating…';
      if (!(await sleep(1100, my))) return;
    }
    go.classList.remove('is-busy'); label.textContent = 'Create Workspace';
    reveal(i);
  }
  prompts.forEach(function (b, i) { b.addEventListener('click', function () { run(i); }); });
  go.addEventListener('click', function () { if (!go.disabled && results.hidden && current >= 0) { token++; reveal(current); } });
  // start (or restart) when this step comes into view; stop when it leaves
  function visible() { return !root.closest('[hidden]'); }
  document.addEventListener('demo:step', function () { if (visible()) run(0); else token++; });
  if (visible()) run(0);
})();

// Step 3: one company in view with its assessment; choosing another below makes it the one in view.
(function () {
  var root = document.querySelector('[data-demo-feature]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  var panels = Array.from(root.querySelectorAll('[data-ft-panel]')), rows = Array.from(root.querySelectorAll('[data-ft-row]'));
  var current = 0;
  function bring(panel) {
    if (reduce) return;
    panel.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 380, easing: EASE });
    panel.querySelectorAll('.dt__q').forEach(function (q, i) {
      q.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 120 + i * 45, easing: EASE, fill: 'backwards' });
    });
  }
  function show(i) {
    current = i;
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    rows.forEach(function (r, k) { r.hidden = k === i; });  // the company in view leaves the list below
    bring(panels[i]);
  }
  rows.forEach(function (r) {
    function pick() { show(Number(r.dataset.ftRow)); root.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
    r.addEventListener('click', pick);
    r.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
  });
  rows.forEach(function (r, k) { r.style.setProperty('--i', k); });
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) bring(panels[current]); });
})();

// Step 4: choosing a company shows its decision makers.
(function () {
  var root = document.querySelector('[data-demo-dm]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  var tabs = Array.from(root.querySelectorAll('[data-dm-co]')), panels = Array.from(root.querySelectorAll('[data-dm-panel]'));
  var current = 0;
  function bring(panel) {
    if (reduce) return;
    panel.querySelectorAll('.dm__group').forEach(function (g, i) {
      g.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 400, delay: i * 90, easing: EASE, fill: 'backwards' });
    });
    panel.querySelectorAll('.dm__card').forEach(function (c, i) {
      c.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 140 + i * 50, easing: EASE, fill: 'backwards' });
    });
  }
  function show(i) {
    current = i;
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    bring(panels[i]);
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { show(Number(t.dataset.dmCo)); }); });
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) bring(panels[current]); });

  // each function group (Scientific / R&D, ...) opens and closes
  root.querySelectorAll('.dm__ghead').forEach(function (btn) {
    var body = document.getElementById(btn.getAttribute('aria-controls'));
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (body._anim) body._anim.cancel();
      if (open) {
        body.hidden = false;
        if (reduce) return;
        var h = body.offsetHeight;
        body._anim = body.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 320, easing: EASE });
        body._anim.onfinish = function () { body._anim = null; };
        body.querySelectorAll('.dm__card').forEach(function (c, i) {
          c.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 340, delay: 100 + i * 50, easing: EASE, fill: 'backwards' });
        });
      } else if (reduce) { body.hidden = true; }
      else {
        body._anim = body.animate([{ height: body.offsetHeight + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 220, easing: EASE });
        body._anim.onfinish = function () { body.hidden = true; body._anim = null; };
      }
    });
  });
})();

// Step 5: the outreach email is drafted for the person you pick, typed out as if the AI is writing it.
(function () {
  var root = document.querySelector('[data-demo-outreach]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var data = JSON.parse(document.getElementById('demo-outreach-data').textContent);
  var $ = function (n) { return root.querySelector('[data-oc-' + n + ']'); };
  var selCo = $('company'), selPerson = $('person'), email = $('email'), subject = $('subject'), message = $('message');
  var statusT = $('status-t'), title = $('title'), form = $('more'), instr = $('instr'), update = $('update'), copy = $('copy');
  var token = 0, ci = 0, pi = 0;
  function sleep(ms, t) { return new Promise(function (res) { setTimeout(function () { res(t === token); }, ms); }); }
  function people() { return data.companies[ci].people; }
  function fillPeople() {
    selPerson.innerHTML = '';
    people().forEach(function (p, i) { selPerson.add(new Option(p.name + ' \u00b7 ' + p.title, i)); });
    selPerson.value = pi;
  }
  async function typeInto(setter, text, my, step, ms) {
    if (reduce) { setter(text); return true; }
    for (var k = step; k < text.length + step; k += step) {
      setter(text.slice(0, k));
      if (!(await sleep(ms, my))) return false;
    }
    setter(text);
    return true;
  }
  async function draft(opts) {
    opts = opts || {};
    var my = ++token, p = people()[pi], co = data.companies[ci], first = p.name.split(' ')[0].replace(',', '');
    root.classList.add('is-drafting');
    copy.disabled = true; update.disabled = true;
    subject.readOnly = true; message.removeAttribute('contenteditable');
    title.textContent = p.name + ' at ' + co.name;
    email.value = p.email;
    subject.value = ''; message.textContent = '';
    statusT.textContent = opts.update ? 'Updating the draft with your instructions\u2026' : 'Reading ' + co.short + '\u2019s profile and fit assessment\u2026';
    if (!reduce && !(await sleep(opts.update ? 500 : 1000, my))) return;
    statusT.textContent = 'Drafting an email to ' + first + '\u2026';
    var d = p.draft, body = opts.short ? d.short : d.body;
    if (!(await typeInto(function (t) { subject.value = t; }, d.subject, my, 2, 16))) return;
    message.classList.add('is-typing');
    if (!(await typeInto(function (t) { message.textContent = t; message.scrollTop = message.scrollHeight; }, body, my, 3, 14))) return;
    message.classList.remove('is-typing');
    root.classList.remove('is-drafting');
    statusT.textContent = 'Draft ready \u2014 review and edit it before you send it';
    subject.readOnly = false; message.setAttribute('contenteditable', 'true');
    copy.disabled = false; update.disabled = false;
  }
  function start(pick) {
    ci = pick.co; pi = pick.person;
    selCo.value = ci; fillPeople();
    draft();
  }
  selCo.addEventListener('change', function () { ci = Number(selCo.value); pi = 0; fillPeople(); instr.value = ''; draft(); });
  selPerson.addEventListener('change', function () { pi = Number(selPerson.value); instr.value = ''; draft(); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (update.disabled) return;
    draft({ update: true, short: /short|brief|concise|trim/i.test(instr.value) });
  });
  copy.addEventListener('click', function () {
    if (copy.disabled) return;
    copy.classList.add('is-done'); copy.textContent = 'Email sent';
    setTimeout(function () { copy.classList.remove('is-done'); copy.textContent = 'Send Email'; }, 1800);
  });
  function visible() { return !root.closest('[hidden]'); }
  function enter() {
    var pick = window.demoOutreachPick; window.demoOutreachPick = null;
    if (!pick) { var sel = document.querySelector('[data-dm-co][aria-selected="true"]'); pick = { co: sel ? Number(sel.dataset.dmCo) : 0, person: 0 }; }
    start(pick);
  }
  document.addEventListener('demo:step', function () { if (visible()) enter(); else { token++; root.classList.remove('is-drafting'); } });
  if (visible()) enter();
})();
