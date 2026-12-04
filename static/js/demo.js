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
  function go(n) {
    n = String(n);
    pick(n); history.replaceState(null, '', '#' + n);
    if (!root.hasAttribute('data-keep-scroll')) window.scrollTo({ top: 0, behavior: window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  window.demoGoto = go;
  // the button under a screen takes you to the next step
  document.addEventListener('click', function (e) {
    var g = e.target.closest('[data-goto-step]');
    if (!g) return;
    if (g.dataset.co !== undefined) window.demoOutreachPick = { co: Number(g.dataset.co), person: Number(g.dataset.person) };  // "Write outreach" on a contact
    go(g.dataset.gotoStep);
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
  var sent = $('sent'), logos = Array.from(root.querySelectorAll('[data-oc-lg]')), sentT = $('sent-t'), sentToken = 0;
  async function playSent() {
    var my = ++sentToken, ok = function () { return my === sentToken; };
    var p = people()[pi];
    $('sent-h').textContent = subject.value; $('sent-b').textContent = message.textContent;
    logos.forEach(function (l) { l.classList.remove('is-on'); });
    sentT.textContent = ''; root.classList.add('is-sent'); sent.hidden = false;
    if (!reduce) sent.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, easing: 'ease-out' });
    for (var i = 0; i < logos.length; i++) {
      if (!reduce) await new Promise(function (res) { setTimeout(res, 550); });
      if (!ok()) return;
      logos[i].classList.add('is-on');
    }
    sentT.textContent = 'Email sent to ' + p.name.split(',')[0] + '. Your inbox, calendar and CRM are up to date.';
  }
  copy.addEventListener('click', function () { if (!copy.disabled) playSent(); });
  $('again').addEventListener('click', function () { sentToken++; sent.hidden = true; root.classList.remove('is-sent'); });
  function visible() { return !root.closest('[hidden]'); }
  function enter() {
    var pick = window.demoOutreachPick; window.demoOutreachPick = null;
    if (!pick) { var sel = document.querySelector('[data-dm-co][aria-selected="true"]'); pick = { co: sel ? Number(sel.dataset.dmCo) : 0, person: 0 }; }
    start(pick);
  }
  document.addEventListener('demo:step', function () { sentToken++; sent.hidden = true; root.classList.remove('is-sent'); if (visible()) enter(); else { token++; root.classList.remove('is-drafting'); } });
  if (visible()) enter();
})();

// Segment 2, step 1: choosing a company shows its signals.
(function () {
  var root = document.querySelector('[data-demo-signals]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  var tabs = Array.from(root.querySelectorAll('[data-sg-co]')), panels = Array.from(root.querySelectorAll('[data-sg-panel]'));
  var current = 0;
  function bring(panel) {
    if (reduce) return;
    panel.querySelectorAll('.sg__item').forEach(function (el, i) {
      el.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 380, delay: i * 70, easing: EASE, fill: 'backwards' });
    });
  }
  function show(i) {
    current = i;
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    bring(panels[i]);
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { show(Number(t.dataset.sgCo)); }); });
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) bring(panels[current]); });
})();

// Segment 2, step 2: Copilot works through "Give me a brief" for the company chosen in step 1, answers, then shows the brief.
(function () {
  var root = document.querySelector('[data-demo-brief]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var data = JSON.parse(document.getElementById('demo-brief-data').textContent);
  var $ = function (n) { return root.querySelector('[data-cp-' + n + ']'); };
  var user = $('user'), steps = $('steps'), answer = $('answer'), brief = $('brief'), body = $('brief-body');
  var token = 0, shown = null;
  function sleep(ms, t) { return new Promise(function (res) { setTimeout(function () { res(t === token); }, reduce ? 0 : ms); }); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function section(title) { var s = el('section', 'cp__sec cp__rise'); s.appendChild(el('h4', '', title)); body.appendChild(s); return s; }

  function renderBrief(c) {
    body.innerHTML = '';
    $('brief-title').textContent = c.name + ' \u2014 account brief';
    $('brief-meta').textContent = 'Prepared for ' + data.customer + ' \u00b7 ' + c.signals.length + ' signals \u00b7 ' + c.met + ' of ' + c.fit.length + ' fit criteria met';
    var s;
    s = section('Why now'); var ul = el('ul'); c.bullets.forEach(function (b) { ul.appendChild(el('li', '', b)); }); s.appendChild(ul);
    s = section('Recent signals'); ul = el('ul', 'cp__sigs');
    c.signals.forEach(function (g) { var li = el('li'); li.appendChild(el('strong', '', g.title)); li.appendChild(el('span', '', g.when + ' \u00b7 ' + g.source)); ul.appendChild(li); }); s.appendChild(ul);
    s = section('Fit with ' + data.customer); ul = el('ul', 'cp__fit');
    c.fit.forEach(function (f) { var li = el('li'); li.appendChild(el('span', 'cp__chk' + (f.ok ? '' : ' cp__chk--no'), f.ok ? '\u2713' : '\u2715')); var d = el('div'); d.appendChild(el('b', '', f.criterion + '. ')); d.appendChild(document.createTextNode(f.why)); li.appendChild(d); ul.appendChild(li); }); s.appendChild(ul);
    if (c.contacts.length) { s = section('Who to talk to'); ul = el('ul'); c.contacts.forEach(function (p) { ul.appendChild(el('li', '', p.name + ' \u2014 ' + p.title)); }); s.appendChild(ul); }
    s = section('Company profile'); var dl = el('dl', 'cp__facts'); c.profile.forEach(function (r) { if (r[1]) { dl.appendChild(el('dt', '', r[0])); dl.appendChild(el('dd', '', r[1])); } }); s.appendChild(dl);
  }
  function markdown(c) {
    var t = ['# ' + c.name + ' \u2014 account brief', '', 'Prepared for ' + data.customer, '', '## Summary', c.response.replace(/ (I\u2019ve|I\'ve|Here is the brief)[^.]*\.?$/, '').trim(), '', '## Why now'];
    c.bullets.forEach(function (b) { t.push('- ' + b); });
    t.push('', '## Recent signals'); c.signals.forEach(function (g) { t.push('- ' + g.title + ' (' + g.when + ', ' + g.source + ')'); });
    t.push('', '## Fit with ' + data.customer); c.fit.forEach(function (f) { t.push('- ' + (f.ok ? '[met] ' : '[not met] ') + f.criterion + ': ' + f.why); });
    if (c.contacts.length) { t.push('', '## Who to talk to'); c.contacts.forEach(function (p) { t.push('- ' + p.name + ', ' + p.title); }); }
    t.push('', '## Company profile'); c.profile.forEach(function (r) { if (r[1]) t.push('- ' + r[0] + ': ' + r[1]); });
    return t.join('\n') + '\n';
  }
  $('download').addEventListener('click', function () {
    if (shown === null) return;
    var c = data.companies[shown], blob = new Blob([markdown(c)], { type: 'text/markdown' }), a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = c.short.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '-brief.md';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });

  async function run(i) {
    var my = ++token, c = data.companies[i]; shown = null;
    user.textContent = 'Give me a brief on ' + c.short; user.classList.remove('cp__rise'); void user.offsetWidth; user.classList.add('cp__rise');
    steps.innerHTML = ''; answer.textContent = ''; answer.classList.remove('is-typing'); brief.hidden = true;
    if (!(await sleep(500, my))) return;
    for (var k = 0; k < c.steps.length; k++) {
      var li = el('li', 'cp__step cp__rise is-active'); li.appendChild(el('span', 'cp__tick')); li.appendChild(el('span', '', c.steps[k])); steps.appendChild(li);
      if (!(await sleep(750, my))) return;
      li.classList.remove('is-active'); li.classList.add('is-done');
    }
    answer.classList.add('is-typing');
    for (var n = 3; n < c.response.length + 3; n += 3) {
      answer.textContent = c.response.slice(0, n);
      if (reduce) break;
      if (!(await sleep(14, my))) return;
    }
    answer.textContent = c.response; answer.classList.remove('is-typing');
    if (!(await sleep(300, my))) return;
    renderBrief(c); brief.hidden = false; shown = i;
    brief.classList.remove('cp__rise'); void brief.offsetWidth; brief.classList.add('cp__rise');
    brief.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest' });
  }
  function visible() { return !root.closest('[hidden]'); }
  function enter() { var sel = document.querySelector('[data-sg-co][aria-selected="true"]'); run(sel ? Number(sel.dataset.sgCo) : 0); }
  document.addEventListener('demo:step', function () { if (visible()) enter(); else token++; });
  if (visible()) enter();
})();

// Segment 2, step 3: each email opens and closes.
(function () {
  var root = document.querySelector('[data-demo-emails]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  root.querySelectorAll('[data-em]').forEach(function (row) {
    var btn = row.querySelector('.em__btn'), panel = document.getElementById(btn.getAttribute('aria-controls'));
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      row.classList.toggle('is-open', open);
      if (panel._anim) panel._anim.cancel();
      if (open) {
        panel.hidden = false;
        if (reduce) return;
        var h = panel.offsetHeight;
        panel._anim = panel.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 340, easing: EASE });
        panel._anim.onfinish = function () { panel._anim = null; };
      } else if (reduce) { panel.hidden = true; }
      else {
        panel._anim = panel.animate([{ height: panel.offsetHeight + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 240, easing: EASE });
        panel._anim.onfinish = function () { panel.hidden = true; panel._anim = null; };
      }
    });
  });
})();

// Segment 3, step 1: tick molecules (or click one to open it); step 2 shows the ones chosen.
(function () {
  var root = document.querySelector('[data-demo-molecules]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  var rows = Array.from(root.querySelectorAll('[data-mt-row]')), bar = root.querySelector('[data-mt-bar]'), count = root.querySelector('[data-mt-count]');
  function chosen() { return rows.filter(function (r) { return r.querySelector('[data-mt-box]').checked; }).map(function (r) { return Number(r.dataset.mtRow); }); }
  function refresh() {
    rows.forEach(function (r) { r.classList.toggle('is-on', r.querySelector('[data-mt-box]').checked); });
    var n = chosen().length, was = !bar.hidden;
    count.textContent = n + ' selected'; bar.hidden = n === 0;
    if (n && !was && !reduce) bar.animate([{ opacity: 0, transform: 'translateY(-6px) scale(.96)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: EASE });
  }
  function rise() {
    if (reduce) return;
    rows.forEach(function (r, i) { r.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: i * 80, easing: EASE, fill: 'backwards' }); });
  }
  rows.forEach(function (r) {
    var box = r.querySelector('[data-mt-box]');
    box.addEventListener('change', refresh);
    r.addEventListener('click', function (e) {
      if (e.target.closest('.mt__c--box')) return;
      window.demoMolPick = [Number(r.dataset.mtRow)];   // click a molecule to open just that one
      window.demoGoto(2);
    });
    r.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target === r) { e.preventDefault(); r.click(); } });
  });
  root.querySelector('[data-mt-clear]').addEventListener('click', function () { rows.forEach(function (r) { r.querySelector('[data-mt-box]').checked = false; }); refresh(); });
  // "Show Details" under the table opens the ticked molecules, or the first one if none are ticked
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-goto-step]');
    if (b && !root.closest('[hidden]')) { var c = chosen(); window.demoMolPick = c.length ? c : [0]; }
  }, true);
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) rise(); });
  refresh();
})();

// Segment 3, step 2: the profile of each molecule chosen, with the score ring filling and the rows arriving.
(function () {
  var root = document.querySelector('[data-demo-mol-detail]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2, .7, .2, 1)';
  var tabs = Array.from(root.querySelectorAll('[data-md-tab]')), panels = Array.from(root.querySelectorAll('[data-md-panel]'));
  var C = 2 * Math.PI * 82, shown = [0];
  function animate(panel) {
    var ring = panel.querySelector('[data-md-ring]'), arc = ring.querySelector('.md__arc'), num = ring.querySelector('[data-md-num]'), score = Number(ring.dataset.score);
    arc.style.strokeDashoffset = C;
    if (reduce) { arc.style.transition = 'none'; arc.style.strokeDashoffset = C * (1 - score / 10); num.textContent = score.toFixed(1); return; }
    requestAnimationFrame(function () { requestAnimationFrame(function () { arc.style.strokeDashoffset = C * (1 - score / 10); }); });
    var t0 = performance.now();
    (function tick(t) { var k = Math.max(0, Math.min(1, (t - t0) / 1100)); num.textContent = (score * (1 - Math.pow(1 - k, 3))).toFixed(1); if (k < 1) requestAnimationFrame(tick); })(t0);
    panel.querySelectorAll('.md__head > *, .md__row').forEach(function (el, i) {
      el.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 380, delay: 120 + i * 70, easing: EASE, fill: 'backwards' });
    });
  }
  function show(i) {
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    animate(panels[i]);
  }
  function enter() {
    shown = (window.demoMolPick && window.demoMolPick.length) ? window.demoMolPick : shown; window.demoMolPick = null;
    tabs.forEach(function (t, k) { t.hidden = shown.indexOf(k) < 0; });
    root.querySelector('[data-md-tabs]').hidden = shown.length < 2;
    show(shown[0]);
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { show(Number(t.dataset.mdTab)); }); });
  root.querySelectorAll('.md__card-h').forEach(function (b) {
    var body = document.getElementById(b.getAttribute('aria-controls'));
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true';
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (body._a) body._a.cancel();
      if (open) { body.hidden = false; if (!reduce) { var h = body.offsetHeight; body._a = body.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 320, easing: EASE }); } }
      else if (reduce) body.hidden = true;
      else { body._a = body.animate([{ height: body.offsetHeight + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 240, easing: EASE }); body._a.onfinish = function () { body.hidden = true; }; }
    });
  });
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) enter(); });
  if (!root.closest('[hidden]')) enter();
})();

// Segment 4, step 1: the calendar. Choosing a tracked conference opens step 2 on it.
(function () {
  var root = document.querySelector('[data-demo-calendar]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var order = ['cphi-milan', 'bio-san-diego'];
  function rise() {
    if (reduce) return;
    root.querySelectorAll('.cf__month').forEach(function (m, i) {
      m.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: i * 45, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' });
    });
  }
  root.querySelectorAll('[data-cf-pick]').forEach(function (b) {
    b.addEventListener('click', function () { window.demoConfPick = Math.max(0, order.indexOf(b.dataset.cfPick)); window.demoGoto(2); });
  });
  // the step button opens the first tracked conference
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-goto-step]') && !root.closest('[hidden]') && window.demoConfPick == null) window.demoConfPick = 0;
  }, true);
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) rise(); });
})();

// Segment 4, step 2: the companies at the chosen conference. Choosing one (or pressing Prepare) carries it into step 3.
(function () {
  var root = document.querySelector('[data-demo-conf]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tabs = Array.from(root.querySelectorAll('[data-cf-tab]')), panels = Array.from(root.querySelectorAll('[data-cf-panel]'));
  var conf = 0;
  window.demoConfCo = 0;
  function rise(panel) {
    if (reduce) return;
    panel.querySelectorAll('.cf2__row').forEach(function (r, i) {
      r.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 400, delay: 60 + i * 80, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' });
    });
  }
  function show(i) {
    conf = i; window.demoConf = i; window.demoConfCo = 0;
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    panels[i].querySelectorAll('[data-cf-co]').forEach(function (r, k) { r.setAttribute('aria-pressed', k === 0 ? 'true' : 'false'); });
    rise(panels[i]);
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { show(Number(t.dataset.cfTab)); }); });
  root.querySelectorAll('[data-cf-co]').forEach(function (r) {
    function select() {
      r.parentNode.querySelectorAll('[data-cf-co]').forEach(function (o) { o.setAttribute('aria-pressed', o === r ? 'true' : 'false'); });
      window.demoConfCo = Number(r.dataset.cfCo);
    }
    r.addEventListener('click', function (e) { select(); if (e.target.closest('[data-cf-prep]')) window.demoGoto(3); });
    r.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target === r) { e.preventDefault(); select(); } });
  });
  document.addEventListener('demo:step', function () {
    if (root.closest('[hidden]')) return;
    if (window.demoConfPick != null) { show(window.demoConfPick); window.demoConfPick = null; } else rise(panels[conf]);
  });
})();

// Segment 4, step 3: Copilot works through the request, answers, then writes the meeting prep brief for the company chosen in step 2.
(function () {
  var root = document.querySelector('[data-demo-meeting]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var data = JSON.parse(document.getElementById('demo-conf-data').textContent);
  var $ = function (n) { return root.querySelector('[data-cp-' + n + ']'); };
  var user = $('user'), steps = $('steps'), answer = $('answer'), brief = $('brief'), body = $('brief-body');
  var token = 0, shown = null;
  function sleep(ms, t) { return new Promise(function (res) { setTimeout(function () { res(t === token); }, reduce ? 0 : ms); }); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function section(title) { var s = el('section', 'cp__sec cp__rise'); s.appendChild(el('h4', '', title)); body.appendChild(s); return s; }
  function list(items) { var ul = el('ul'); items.forEach(function (t) { ul.appendChild(el('li', '', t)); }); return ul; }

  function renderBrief(cf, c) {
    body.innerHTML = '';
    $('brief-title').textContent = c.short + ' at ' + cf.name + ' \u2014 meeting prep';
    $('brief-meta').textContent = 'Prepared for ' + data.customer + ' \u00b7 ' + cf.when + ' \u00b7 ' + cf.city;
    var s = section('Goal for the meeting'); s.appendChild(el('p', '', c.goal));
    s = section('Why meet them'); s.appendChild(list(c.bullets));
    s = section('Who to meet');
    if (c.contacts.length) s.appendChild(list(c.contacts.map(function (p) { return p.name + ' \u2014 ' + p.title; })));
    else s.appendChild(el('p', '', 'No named contacts yet. Ask the team at their booth for an introduction to CMC or process development.'));
    s = section('Recent signals'); var ul = el('ul', 'cp__sigs');
    c.signals.forEach(function (g) { var li = el('li'); li.appendChild(el('strong', '', g.title)); li.appendChild(el('span', '', g.when + ' \u00b7 ' + g.source)); ul.appendChild(li); }); s.appendChild(ul);
    s = section('Fit with ' + data.customer); ul = el('ul', 'cp__fit');
    c.fit.forEach(function (f) { var li = el('li'); li.appendChild(el('span', 'cp__chk' + (f.ok ? '' : ' cp__chk--no'), f.ok ? '\u2713' : '\u2715')); var d = el('div'); d.appendChild(el('b', '', f.criterion + '. ')); d.appendChild(document.createTextNode(f.why)); li.appendChild(d); ul.appendChild(li); }); s.appendChild(ul);
    s = section('Questions to ask'); s.appendChild(list(c.questions));
    s = section('Before you go'); s.appendChild(list(c.to_do));
  }
  function markdown(cf, c) {
    var t = ['# ' + c.short + ' at ' + cf.name + ' \u2014 meeting prep', '', 'Prepared for ' + data.customer + ' \u00b7 ' + cf.when + ' \u00b7 ' + cf.city, '', '## Goal for the meeting', c.goal, '', '## Why meet them'];
    c.bullets.forEach(function (b) { t.push('- ' + b); });
    t.push('', '## Who to meet'); if (c.contacts.length) c.contacts.forEach(function (p) { t.push('- ' + p.name + ', ' + p.title); }); else t.push('- No named contacts yet');
    t.push('', '## Recent signals'); c.signals.forEach(function (g) { t.push('- ' + g.title + ' (' + g.when + ', ' + g.source + ')'); });
    t.push('', '## Fit with ' + data.customer); c.fit.forEach(function (f) { t.push('- ' + (f.ok ? '[met] ' : '[not met] ') + f.criterion + ': ' + f.why); });
    t.push('', '## Questions to ask'); c.questions.forEach(function (q) { t.push('- ' + q); });
    t.push('', '## Before you go'); c.to_do.forEach(function (q) { t.push('- [ ] ' + q); });
    return t.join('\n') + '\n';
  }
  $('download').addEventListener('click', function () {
    if (!shown) return;
    var blob = new Blob([markdown(shown[0], shown[1])], { type: 'text/markdown' }), a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = shown[1].short.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '-meeting-prep.md';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });

  async function run(ci, i) {
    var my = ++token, cf = data.conferences[ci], c = cf.companies[i]; shown = null;
    user.textContent = 'Prepare my meeting with ' + c.short + ' at ' + cf.name; user.classList.remove('cp__rise'); void user.offsetWidth; user.classList.add('cp__rise');
    steps.innerHTML = ''; answer.textContent = ''; answer.classList.remove('is-typing'); brief.hidden = true;
    if (!(await sleep(500, my))) return;
    for (var k = 0; k < c.steps.length; k++) {
      var li = el('li', 'cp__step cp__rise is-active'); li.appendChild(el('span', 'cp__tick')); li.appendChild(el('span', '', c.steps[k])); steps.appendChild(li);
      if (!(await sleep(750, my))) return;
      li.classList.remove('is-active'); li.classList.add('is-done');
    }
    var text = c.response.replace(/\s*(I\u2019ve put|I've put|Here is|Here\u2019s)[^.]*\.$/, '').trim() + ' Here is your meeting brief.';
    answer.classList.add('is-typing');
    for (var n = 3; n < text.length + 3; n += 3) {
      answer.textContent = text.slice(0, n);
      if (reduce) break;
      if (!(await sleep(14, my))) return;
    }
    answer.textContent = text; answer.classList.remove('is-typing');
    if (!(await sleep(300, my))) return;
    renderBrief(cf, c); brief.hidden = false; shown = [cf, c];
    brief.classList.remove('cp__rise'); void brief.offsetWidth; brief.classList.add('cp__rise');
    brief.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest' });
  }
  function visible() { return !root.closest('[hidden]'); }
  document.addEventListener('demo:step', function () { if (visible()) run(window.demoConf || 0, window.demoConfCo || 0); else token++; });
  if (visible()) run(window.demoConf || 0, window.demoConfCo || 0);
})();

// Segment 5, step 1: choosing "Add to Salesforce" on an account carries it into the CRM in step 2.
(function () {
  var root = document.querySelector('[data-demo-crm-cards]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  root.querySelectorAll('[data-crm-add]').forEach(function (b) {
    b.addEventListener('click', function () {
      window.demoCrmPick = Number(b.dataset.crmAdd);
      b.textContent = 'Added \u2713';
      setTimeout(function () { window.demoGoto(2); }, reduce ? 0 : 450);
    });
  });
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-goto-step]') && !root.closest('[hidden]') && window.demoCrmPick == null) window.demoCrmPick = 0;
  }, true);
  document.addEventListener('demo:step', function () {
    if (root.closest('[hidden]')) return;
    root.querySelectorAll('[data-crm-add]').forEach(function (b) { b.innerHTML = b.dataset.label || b.innerHTML; });
    if (reduce) return;
    root.querySelectorAll('.cr__card').forEach(function (c, i) { c.animate([{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: i * 90, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' }); });
  });
  root.querySelectorAll('[data-crm-add]').forEach(function (b) { b.dataset.label = b.innerHTML; });
})();

// Segment 5, step 2: the Excellgene CRM. The account pushed in step 1 appears as New; stages, search, sorting, tabs and fields all work.
(function () {
  var root = document.querySelector('[data-demo-crm]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var data = JSON.parse(document.getElementById('demo-crm-data').textContent);
  var $ = function (n) { return root.querySelector('[data-crm-' + n + ']'); };
  var rows = [], stage = null, tab = 'accounts', sel = 0, asc = true, query = '';
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function chip(st) { return el('span', 'cr__chip cr__chip--' + st.toLowerCase(), st); }
  function initials(n) { return n.split(' ').map(function (w) { return w[0]; }).slice(0, 2).join(''); }

  function renderStages() {
    var box = $('stages'); box.innerHTML = '';
    data.stages.forEach(function (st) {
      var n = rows.filter(function (r) { return r.stage === st; }).length;
      var b = el('button', 'cr__stage' + (stage === st ? ' is-on' : '')); b.type = 'button'; b.setAttribute('aria-pressed', stage === st ? 'true' : 'false');
      b.appendChild(el('strong', '', st)); b.appendChild(el('span', '', n + (n === 1 ? ' account' : ' accounts')));
      b.addEventListener('click', function () { stage = stage === st ? null : st; renderStages(); renderRows(); });
      box.appendChild(b);
    });
  }
  function renderRows(flash) {
    var body = $('rows'); body.innerHTML = '';
    var list = rows.map(function (r, i) { return { r: r, i: i }; }).filter(function (x) {
      return (!stage || x.r.stage === stage) && (!query || x.r.name.toLowerCase().indexOf(query) >= 0);
    });
    list.sort(function (a, b) { return a.r.isNew === b.r.isNew ? (asc ? 1 : -1) * a.r.name.localeCompare(b.r.name) : (a.r.isNew ? 1 : -1); });
    $('arrow').textContent = asc ? '\u2191' : '\u2193';
    $('empty').hidden = list.length > 0;
    list.forEach(function (x) {
      var tr = el('tr', x.r.isNew ? 'is-new' : ''); tr.tabIndex = 0;
      var td = el('td', '', x.r.name); if (x.r.isNew) td.appendChild(el('span', 'cr__new', 'New')); tr.appendChild(td);
      tr.appendChild(el('td', '', x.r.industry));
      var st = el('td'); st.appendChild(chip(x.r.stage)); tr.appendChild(st);
      tr.appendChild(el('td', '', x.r.owner));
      function open() { sel = x.i; show('details'); }
      tr.addEventListener('click', open);
      tr.addEventListener('keydown', function (e) { if (e.key === 'Enter') open(); });
      body.appendChild(tr);
      if (flash && x.r.isNew && !reduce) tr.animate([{ opacity: 0, transform: 'translateY(-10px)', backgroundColor: '#BFE3C9' }, { opacity: 1, transform: 'none', backgroundColor: '#EAF4EC' }], { duration: 900, easing: 'cubic-bezier(.2, .7, .2, 1)' });
    });
  }
  function fillForm() {
    var r = rows[sel], f = $('form');
    $('dtitle').textContent = 'Account details';
    ['name', 'industry', 'owner', 'hq', 'employees', 'founded', 'next'].forEach(function (k) { f.elements[k].value = r[k] || ''; });
    f.elements.stage.value = r.stage; $('saved').textContent = '';
  }
  function fillContacts() {
    var r = rows[sel], ul = $('contacts'); ul.innerHTML = '';
    $('ctitle').textContent = 'Contacts at ' + r.name;
    data.contacts.forEach(function (c) {
      var li = el('li'); li.appendChild(el('span', 'cr__av', initials(c.name)));
      var d = el('div'); d.appendChild(el('strong', '', c.name)); d.appendChild(el('span', '', c.title)); li.appendChild(d);
      li.appendChild(el('span', '', c.email)); ul.appendChild(li);
    });
  }
  function show(t) {
    tab = t;
    root.querySelectorAll('[data-crm-tab]').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.crmTab === t ? 'true' : 'false'); });
    root.querySelectorAll('[data-crm-panel]').forEach(function (p) { p.hidden = p.dataset.crmPanel !== t; });
    if (t === 'details') fillForm(); if (t === 'contacts') fillContacts();
    var p = root.querySelector('[data-crm-panel="' + t + '"]');
    if (!reduce) p.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: 'ease-out' });
  }
  var select = $('stage-select');
  data.stages.forEach(function (st) { var o = el('option', '', st); o.value = st; select.appendChild(o); });
  root.querySelectorAll('[data-crm-tab]').forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.crmTab); }); });
  $('search').addEventListener('input', function (e) { query = e.target.value.trim().toLowerCase(); renderRows(); });
  $('sort').addEventListener('click', function () { asc = !asc; renderRows(); });
  $('form').addEventListener('input', function (e) {
    var r = rows[sel]; r[e.target.name] = e.target.value;
    $('saved').textContent = 'Saved to ' + data.customer + ' CRM';
    renderStages(); renderRows();
  });

  function enter() {
    var pick = window.demoCrmPick == null ? 0 : window.demoCrmPick; window.demoCrmPick = null;
    var a = data.new[pick];
    rows = data.existing.map(function (r) { return { name: r.name, industry: 'Biotechnology', owner: r.owner, stage: r.stage, hq: r.hq, isNew: false }; });
    rows.push({ name: a.name.replace(/,? (Inc|Ltd)\.?$/, ''), industry: 'Biotechnology', owner: data.customer + ' BD', stage: 'Qualified', hq: a.hq, employees: a.employees, founded: a.founded, isNew: true });
    sel = rows.length - 1; stage = null; query = ''; $('search').value = '';
    renderStages(); show('accounts'); renderRows(true);
  }
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) enter(); });
  if (!root.closest('[hidden]')) enter();
})();

// Segment 6: RFP build and tracking. Shared helpers.
var rfUtil = (function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  return {
    reduce: reduce,
    el: function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; },
    rise: function (nodes, step) {
      if (reduce) return;
      Array.from(nodes).forEach(function (n, i) { n.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 380, delay: i * (step || 60), easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' }); });
    },
    count: function (node, to) {
      if (reduce) { node.textContent = to; return; }
      var t0 = performance.now();
      (function tick() { var k = Math.max(0, Math.min(1, (performance.now() - t0) / 900)); node.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(tick); })();
    },
    wait: function (ms, ok) { return new Promise(function (res) { setTimeout(function () { res(ok()); }, reduce ? 0 : ms); }); }
  };
})();

// Step 1: the opportunity record. The Salesforce card syncs on request.
(function () {
  var root = document.querySelector('[data-demo-rfp-opp]');
  if (!root) return;
  var msg = root.querySelector('[data-rf-sync-msg]'), sync = root.querySelector('[data-rf-sync]');
  sync.addEventListener('click', function () {
    sync.disabled = true; sync.textContent = 'Syncing\u2026'; msg.textContent = '';
    setTimeout(function () { sync.disabled = false; sync.textContent = 'Sync to Salesforce'; msg.textContent = 'Synced just now: account, contacts and RFP state are up to date.'; }, rfUtil.reduce ? 0 : 900);
  });
  root.querySelector('[data-rf-open-sf]').addEventListener('click', function () { msg.textContent = 'In the live product this opens the account in Salesforce.'; });
  document.addEventListener('demo:step', function () {
    if (root.closest('[hidden]')) return;
    msg.textContent = '';
    rfUtil.rise(root.querySelectorAll('.rf1__inbound, .rf1__facts li, .rf1__next, .rf__card'), 55);
  });
})();

// Step 2: Copilot reads the RFP, fills the requirements matrix and writes the bid memo.
(function () {
  var root = document.querySelector('[data-demo-rfp-build]');
  if (!root) return;
  var $ = function (n) { return root.querySelector('[data-rf-' + n + ']'); };
  var steps = $('steps'), answer = $('answer'), result = $('result'), token = 0;
  var STEPS = ['Reading ADC-RFP-2026-011 (60 pages)', 'Extracting 28 requirements with section, site and owner', 'Matching each requirement to approved content',
               'Running the feasibility pass: what we can and cannot answer', 'Drafting answers with citations', 'Writing the bid decision memo'];
  var TEXT = 'I found 28 requirements. 13 are confirmed from approved content, 8 need review, 3 have no approved answer yet and 2 need a decision. The recommended route is S10, S03, then S07, and the posture is Bid, conditional. Here is the response workspace and the bid decision memo.';
  function tab(name) {
    root.querySelectorAll('[data-rf-tab]').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.rfTab === name ? 'true' : 'false'); });
    root.querySelectorAll('[data-rf-panel]').forEach(function (p) { p.hidden = p.dataset.rfPanel !== name; });
    var p = root.querySelector('[data-rf-panel="' + name + '"]'); rfUtil.rise(p.children, 40);
  }
  root.querySelectorAll('[data-rf-tab]').forEach(function (b) { b.addEventListener('click', function () { tab(b.dataset.rfTab); }); });
  root.querySelectorAll('[data-rf-filter]').forEach(function (b) {
    b.addEventListener('click', function () {
      root.querySelectorAll('[data-rf-filter]').forEach(function (o) { o.classList.toggle('is-on', o === b); });
      root.querySelectorAll('.rf2__row').forEach(function (r) {
        var show = !b.dataset.rfFilter || r.dataset.rfRow === b.dataset.rfFilter;
        r.hidden = !show; var more = r.nextElementSibling; if (!show) { more.hidden = true; r.setAttribute('aria-expanded', 'false'); }
      });
    });
  });
  root.querySelectorAll('.rf2__row').forEach(function (r) {
    function toggle() { var more = r.nextElementSibling, open = more.hidden; more.hidden = !open; r.setAttribute('aria-expanded', open ? 'true' : 'false'); }
    r.addEventListener('click', toggle);
    r.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
  });
  async function run() {
    var my = ++token, ok = function () { return my === token; };
    steps.innerHTML = ''; answer.textContent = ''; answer.classList.remove('is-typing'); result.hidden = true;
    root.querySelectorAll('[data-rf-filter]')[0].click(); tab('req');
    if (!(await rfUtil.wait(450, ok))) return;
    for (var k = 0; k < STEPS.length; k++) {
      var li = rfUtil.el('li', 'cp__step cp__rise is-active'); li.appendChild(rfUtil.el('span', 'cp__tick')); li.appendChild(rfUtil.el('span', '', STEPS[k])); steps.appendChild(li);
      if (!(await rfUtil.wait(700, ok))) return;
      li.classList.remove('is-active'); li.classList.add('is-done');
    }
    answer.classList.add('is-typing');
    for (var n = 4; n < TEXT.length + 4; n += 4) { answer.textContent = TEXT.slice(0, n); if (rfUtil.reduce) break; if (!(await rfUtil.wait(14, ok))) return; }
    answer.textContent = TEXT; answer.classList.remove('is-typing');
    if (!(await rfUtil.wait(250, ok))) return;
    result.hidden = false;
    rfUtil.count($('count'), 28); root.querySelectorAll('[data-rf-n]').forEach(function (n) { rfUtil.count(n, Number(n.dataset.rfN)); });
    rfUtil.rise(root.querySelectorAll('.rf2__row'), 25);
    result.scrollIntoView({ behavior: rfUtil.reduce ? 'auto' : 'smooth', block: 'nearest' });
  }
  function visible() { return !root.closest('[hidden]'); }
  document.addEventListener('demo:step', function () { if (visible()) run(); else token++; });
  if (visible()) run();
})();

// Step 3: each question and decision is routed to the person responsible.
(function () {
  var root = document.querySelector('[data-demo-rfp-route]');
  if (!root) return;
  var items = Array.from(root.querySelectorAll('.rf3__item')), msg = root.querySelector('[data-rf-routed-msg]'), people = root.querySelector('[data-rf-people]'), token = 0;
  items.forEach(function (it) {
    var row = it.querySelector('.rf3__row'), more = it.querySelector('.rf3__more');
    row.addEventListener('click', function () { var open = more.hidden; more.hidden = !open; row.setAttribute('aria-expanded', open ? 'true' : 'false'); });
  });
  root.querySelectorAll('[data-rf-rfilter]').forEach(function (b) {
    b.addEventListener('click', function () {
      root.querySelectorAll('[data-rf-rfilter]').forEach(function (o) { o.classList.toggle('is-on', o === b); });
      items.forEach(function (it) { it.hidden = !!b.dataset.rfRfilter && it.dataset.rfItem !== b.dataset.rfRfilter; });
    });
  });
  function setRouted(it, on) { it.querySelector('.rf3__wait').hidden = on; it.querySelector('.rf3__who').hidden = !on; }
  async function run() {
    var my = ++token, ok = function () { return my === token; };
    items.forEach(function (it) { setRouted(it, false); }); people.hidden = true; msg.textContent = items.length + ' items found while drafting';
    root.querySelector('[data-rf-rfilter=""]').click();
    rfUtil.rise(items, 45);
    if (!(await rfUtil.wait(900, ok))) return;
    for (var i = 0; i < items.length; i++) {
      setRouted(items[i], true);
      var who = items[i].querySelector('.rf3__who');
      if (!rfUtil.reduce) who.animate([{ opacity: 0, transform: 'translateX(-14px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'cubic-bezier(.2, .7, .2, 1)' });
      msg.textContent = 'Routing\u2026 ' + (i + 1) + ' of ' + items.length;
      if (!(await rfUtil.wait(420, ok))) return;
    }
    msg.textContent = 'All ' + items.length + ' items routed, and everyone has been notified';
    people.hidden = false; rfUtil.rise([people], 0);
  }
  function visible() { return !root.closest('[hidden]'); }
  document.addEventListener('demo:step', function () { if (visible()) run(); else token++; });
  if (visible()) run();
})();

// Step 4: sponsor responses are tracked and every change is synced to the CRM.
(function () {
  var root = document.querySelector('[data-demo-rfp-track]');
  if (!root) return;
  var states = Array.from(root.querySelectorAll('[data-rf-states] li')), log = root.querySelector('[data-rf-log]'), openN = root.querySelector('[data-rf-open]'), token = 0;
  var items = Array.from(root.querySelectorAll('[data-rf-clar]'));
  var START = [
    ['1 Oct', 'Proposal submitted', 'Account stage set to Proposal submitted'],
    ['9 Oct', 'Sponsor question from the CTO', 'Routed to Arjun Mehta, due 16 Oct'],
    ['9 Oct', 'Record moved to Customer diligence', 'State synced to Salesforce'],
    ['12 Oct', 'Sponsor question from Quality', 'Routed to Ingrid Larsen, due 19 Oct'],
    ['14 Oct', 'Sponsor question from Outsourcing', 'Routed to Sofie Van Damme, due 21 Oct'],
    ['14 Oct', 'Scope change logged', 'S07 is assessing; commercial re-prices after the technical answer']
  ];
  function addLog(when, head, sub) {
    var li = rfUtil.el('li'); li.appendChild(document.createTextNode(head)); li.appendChild(rfUtil.el('span', '', when + ' \u00b7 ' + sub)); log.insertBefore(li, log.firstChild);
    if (!rfUtil.reduce) li.animate([{ opacity: 0, transform: 'translateY(-8px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'ease-out' });
  }
  function recount() { openN.textContent = items.filter(function (it) { return !it.querySelector('[data-rf-status]').classList.contains('is-done'); }).length; }
  items.forEach(function (it, i) {
    var btn = it.querySelector('[data-rf-answer]'), st = it.querySelector('[data-rf-status]');
    btn.addEventListener('click', function () {
      st.textContent = 'Answered'; st.classList.add('is-done'); btn.disabled = true; btn.textContent = 'Answered \u2713';
      addLog('Just now', 'Answer sent to the sponsor', 'Salesforce updated for ' + it.querySelector('.t-meta:last-of-type').textContent.split(',')[0]);
      recount();
      if (!openN.textContent || openN.textContent === '0') addLog('Just now', 'All sponsor questions answered', 'Next milestone: site audits, 2 to 13 Nov');
    });
  });
  async function run() {
    var my = ++token, ok = function () { return my === token; };
    log.innerHTML = ''; states.forEach(function (s) { s.className = ''; });
    items.forEach(function (it) { var st = it.querySelector('[data-rf-status]'); st.textContent = st.dataset.orig || st.textContent; st.dataset.orig = st.textContent; st.classList.remove('is-done'); var b = it.querySelector('[data-rf-answer]'); b.disabled = false; b.textContent = 'Mark answered'; });
    recount(); rfUtil.rise(root.querySelectorAll('.rf4__item, .rf4__sync, .rf__card'), 70);
    for (var i = 0; i < START.length; i++) {
      if (!(await rfUtil.wait(i === 0 ? 700 : 650, ok))) return;
      addLog(START[i][0], START[i][1], START[i][2]);
      if (i === 0) { states[0].className = 'is-done'; states[1].className = 'is-done'; states[2].className = 'is-now'; }
      if (i === 2) { states[2].className = 'is-done'; states[3].className = 'is-now'; }
    }
  }
  function visible() { return !root.closest('[hidden]'); }
  document.addEventListener('demo:step', function () { if (visible()) run(); else token++; });
  if (visible()) run();
})();

// Segment 7: growing bars and counters, shared by the insight views and the dashboard.
function inAnimate(root) {
  if (rfUtil.reduce) return;
  root.querySelectorAll('[data-in-grow]').forEach(function (b, i) {
    var y = b.dataset.inGrow === 'y';
    b.animate(y ? [{ transform: 'scaleY(0)' }, { transform: 'scaleY(1)' }] : [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: 700, delay: 150 + i * 60, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' });
  });
  root.querySelectorAll('.in__rise').forEach(function (n, i) { n.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: i * 70, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'backwards' }); });
  root.querySelectorAll('[data-in-count]').forEach(function (n) { rfUtil.count(n, Number(n.dataset.inCount)); });
}

// Steps 1 and 2: Copilot is asked a question, reads a few databases, answers, then the views appear.
(function () {
  var roots = document.querySelectorAll('[data-demo-ins]');
  if (!roots.length) return;
  var data = JSON.parse(document.getElementById('demo-ins-data').textContent);
  Array.prototype.forEach.call(roots, function (root) {
    var d = data[root.dataset.demoIns], token = 0, $ = function (n) { return root.querySelector('[data-in-' + n + ']'); };
    var user = $('user'), steps = $('steps'), answer = $('answer'), result = $('result');
    async function run() {
      var my = ++token, ok = function () { return my === token; };
      user.textContent = d.q; steps.innerHTML = ''; answer.textContent = ''; answer.classList.remove('is-typing'); result.hidden = true;
      if (!(await rfUtil.wait(500, ok))) return;
      for (var k = 0; k < d.steps.length; k++) {
        var li = rfUtil.el('li', 'cp__step cp__rise is-active'); li.appendChild(rfUtil.el('span', 'cp__tick')); li.appendChild(rfUtil.el('span', '', d.steps[k])); steps.appendChild(li);
        if (!(await rfUtil.wait(700, ok))) return;
        li.classList.remove('is-active'); li.classList.add('is-done');
      }
      answer.classList.add('is-typing');
      for (var n = 4; n < d.answer.length + 4; n += 4) { answer.textContent = d.answer.slice(0, n); if (rfUtil.reduce) break; if (!(await rfUtil.wait(14, ok))) return; }
      answer.textContent = d.answer; answer.classList.remove('is-typing');
      if (!(await rfUtil.wait(250, ok))) return;
      result.hidden = false; inAnimate(result);
      result.scrollIntoView({ behavior: rfUtil.reduce ? 'auto' : 'smooth', block: 'nearest' });
    }
    function visible() { return !root.closest('[hidden]'); }
    document.addEventListener('demo:step', function () { if (visible()) run(); else token++; });
    if (visible()) run();
  });
})();

// Step 3: the dashboard, with Export and Share.
(function () {
  var root = document.querySelector('[data-demo-dash]');
  if (!root) return;
  var $ = function (n) { return root.querySelector('[data-in-' + n + ']'); };
  var pop = $('pop'), btn = $('share'), msg = $('msg'), toast = $('toast'), avatars = $('avatars');
  var shared = [];
  function setOpen(open) { pop.hidden = !open; btn.setAttribute('aria-expanded', open ? 'true' : 'false'); if (open) msg.textContent = ''; }
  btn.addEventListener('click', function (e) { e.stopPropagation(); setOpen(pop.hidden); });
  pop.addEventListener('click', function (e) { e.stopPropagation(); });
  document.addEventListener('click', function () { if (!pop.hidden) setOpen(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !pop.hidden) { setOpen(false); btn.focus(); } });
  $('copy').addEventListener('click', function () {
    try { navigator.clipboard.writeText(location.href); } catch (e) { /* not available */ }
    msg.textContent = 'Link copied';
  });
  $('send').addEventListener('click', function () {
    var names = Array.from(pop.querySelectorAll('[data-in-mate]:checked')).map(function (c) { return c.value; });
    if (!names.length) { msg.textContent = 'Choose at least one teammate'; return; }
    shared = names; avatars.innerHTML = '';
    names.forEach(function (n) { var s = rfUtil.el('span', 'rf3__av', n.split(' ').map(function (w) { return w[0]; }).join('')); s.title = n; avatars.appendChild(s); });
    setOpen(false);
    toast.textContent = 'Shared with ' + names.join(', ') + '. They have been emailed a link.'; toast.hidden = false;
    if (!rfUtil.reduce) toast.animate([{ opacity: 0, transform: 'translateY(-6px)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: 'ease-out' });
  });
  $('export').addEventListener('click', function () {
    var rows = [['Metric', 'Value']];
    root.querySelectorAll('.in__kpi').forEach(function (k) { rows.push([k.querySelector('.rf__k').textContent, k.querySelector('strong').textContent]); });
    root.querySelectorAll('.in__bars li').forEach(function (li) { var r = li.querySelector('.in__row'); if (r) rows.push([r.children[0].textContent, r.children[1].textContent]); });
    var blob = new Blob([rows.map(function (r) { return r.map(function (c) { return '"' + c.replace(/"/g, '""') + '"'; }).join(','); }).join('\n') + '\n'], { type: 'text/csv' }), a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'dashboard.csv'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) { toast.hidden = !shared.length; setOpen(false); inAnimate(root); } });
})();

// Screens that wait for a click still play on their own if nobody touches them. Steps are never advanced automatically.
(function () {
  function autoplay(sel, delay, play) {
    var root = document.querySelector(sel);
    if (!root) return;
    var timer, touched = false;
    ['pointerdown', 'keydown'].forEach(function (ev) { root.addEventListener(ev, function () { touched = true; clearTimeout(timer); }); });
    function arm() {
      clearTimeout(timer); touched = false;
      if (root.closest('[hidden]')) return;
      timer = setTimeout(function () { if (!touched && !root.closest('[hidden]')) play(root); }, delay);
    }
    document.addEventListener('demo:step', arm);
    arm();
  }
  // Segment 2, step 3: the first email opens.
  autoplay('[data-demo-emails]', 900, function (root) { var b = root.querySelector('.em__btn'); if (b && b.getAttribute('aria-expanded') !== 'true') b.click(); });
  // Segment 3, step 1: two molecules get ticked, one after the other.
  autoplay('[data-demo-molecules]', 1200, function (root) {
    var boxes = Array.from(root.querySelectorAll('[data-mt-box]')).slice(0, 2);
    boxes.forEach(function (b, i) { setTimeout(function () { b.checked = true; b.dispatchEvent(new Event('change', { bubbles: true })); }, i * 600); });
  });
  // Segment 1, step 1: the first company opens to its fit assessment.
  autoplay('[data-demo-table]', 1200, function (root) { var r = root.querySelector('[data-dt-row]'); if (r && r.getAttribute('aria-expanded') !== 'true') r.click(); });
  // Segment 6, step 3: the first routed question opens.
  autoplay('[data-demo-rfp-route]', 4200, function (root) { var b = root.querySelector('.rf3__row'); if (b && b.getAttribute('aria-expanded') !== 'true') b.click(); });
  // Segment 6, step 1: the Salesforce card syncs.
  autoplay('[data-demo-rfp-opp]', 1400, function (root) { var s = root.querySelector('[data-rf-sync]'); if (s && !s.disabled) s.click(); });
})();

// Segment 1, step 4: BioLens searches for the decision makers, then they appear with their contact options and who on the team knows them.
(function () {
  var root = document.querySelector('[data-demo-contacts]');
  if (!root) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, token = 0;
  var cards = Array.from(root.querySelectorAll('[data-dc-card]')), statusT = root.querySelector('[data-dc-status-t]'), status = root.querySelector('[data-dc-status]');
  function wait(ms, my) { return new Promise(function (res) { setTimeout(function () { res(my === token); }, reduce ? 0 : ms); }); }
  async function run() {
    var my = ++token;
    cards.forEach(function (c) { c.hidden = true; });
    status.classList.add('is-working');
    var lines = ['Searching LinkedIn and company sites for decision makers\u2026', 'Finding their emails and contact options\u2026', 'Checking who on your team already knows them\u2026'];
    for (var i = 0; i < lines.length; i++) { statusT.textContent = lines[i]; if (!(await wait(900, my))) return; }
    statusT.textContent = 'Found ' + cards.length + ' decision makers';
    status.classList.remove('is-working');
    for (var k = 0; k < cards.length; k++) {
      cards[k].hidden = false;
      if (!reduce) cards[k].animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 380, easing: 'cubic-bezier(.2, .7, .2, 1)' });
      if (!(await wait(420, my))) return;
    }
  }
  document.addEventListener('demo:step', function () { if (!root.closest('[hidden]')) run(); else token++; });
  if (!root.closest('[hidden]')) run();
})();
