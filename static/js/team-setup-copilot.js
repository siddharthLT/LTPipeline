// Team setup as a conversation. The answers live in the inputs inside the composer (one question shown at a time);
// the thread above is drawn from them, so editing an answer is just showing that question again.
(function () {
  var root = document.querySelector('[data-copilot]');
  if (!root) return;
  var DEBOUNCE = 2000, RETRY = 20000;
  var $ = function (s) { return root.querySelector(s); };
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
  var questions = Array.from(root.querySelectorAll('[data-question]'));
  var navs = Array.from(root.querySelectorAll('[data-section]'));
  var thread = $('[data-thread]'), scroller = $('[data-scroll]'), composer = $('[data-composer]');
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var wide = matchMedia('(min-width: 1180px)');
  var dirty = new Set(), timer = null, inFlight = null, problem = '';
  var saved = JSON.parse(document.getElementById('ts-saved').textContent);
  var current = 0;      // index of the question in the composer; questions.length means the end
  var frontier = 0;     // how far the conversation has got; editing goes back and then returns here
  var typing = null;
  var review = -1;      // on returning: the earlier answer put back in the composer to confirm

  // ---- reading answers (same shapes the save endpoint takes from the form) ----
  function valueOf(name) {
    var els = Array.from(root.querySelectorAll('[name="' + name + '"]'));
    if (els[0].dataset.key) {
      return Array.from(els[0].closest('[data-people]').querySelectorAll('[data-person]')).map(function (row) {
        var person = {};
        row.querySelectorAll('[data-key]').forEach(function (i) { person[i.dataset.key] = i.type === 'checkbox' ? i.checked : i.value; });
        return person;
      });
    }
    if (els[0].type === 'checkbox') return els.filter(function (e) { return e.checked; }).map(function (e) { return e.value; });
    if (els[0].type === 'radio') return (els.find(function (e) { return e.checked; }) || {}).value || '';
    return els[0].value;
  }
  function otherTexts(q) {
    return Array.from(q.querySelectorAll('.ts__other')).map(function (box) {
      return { box: box, on: q.querySelector('input[value="' + box.dataset.otherFor + '"]').checked };
    });
  }
  function people(q) {
    return valueOf(q.dataset.question).filter(function (p) { return (p.name + p.email + p.territory).trim(); });
  }
  // Something has been given, complete or not: it is worth showing back.
  function filled(q) {
    if (q.dataset.kind === 'people') return people(q).length > 0;
    return [].concat(valueOf(q.dataset.question)).join('').trim() !== '';
  }
  // Same completion rule as the form.
  function answered(q) {
    var value = valueOf(q.dataset.question);
    if (q.dataset.kind === 'paragraph') return value.trim() !== '';
    if (q.dataset.kind === 'people') return value.some(function (p) { return p.name.trim() && p.territory.trim(); });
    return filled(q) && otherTexts(q).every(function (o) { return !o.on || o.box.value.trim() !== ''; });
  }
  var required = questions.filter(function (q) { return !('optional' in q.dataset); });
  var missing = function () { return required.filter(function (q) { return !answered(q); }); };
  var inSection = function (key) { return questions.filter(function (q) { return q.dataset.in === key; }); };
  var navOf = function (key) { return navs.find(function (n) { return n.dataset.section === key; }); };

  // ---- the thread ----
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function button(cls, text, fn) {
    var b = el('button', cls, text);
    b.type = 'button';
    b.addEventListener('click', fn);
    return b;
  }

  function divider(key) {
    var d = el('p', 'cp__divider');
    d.dataset.divider = key;
    d.appendChild(el('span', '', navOf(key).dataset.title));
    return d;
  }

  function ask(q, opening) {
    var m = el('div', 'cp__ask');
    var nav = navOf(q.dataset.in);
    if (opening && nav.dataset.intro) m.appendChild(el('p', 'cp__intro', nav.dataset.intro));
    var p = el('p', 'cp__question', q.dataset.title);
    m.appendChild(p);
    var help = q.dataset.help;
    if ('optional' in q.dataset && help.indexOf('Optional') !== 0) help = (help + ' Optional.').trim();
    if (help) m.appendChild(el('p', 'cp__help', help));
    return m;
  }

  function reply(q, index) {
    var wrap = el('div', 'cp__reply');
    var bubble = el('div', 'cp__bubble');
    if (!filled(q)) {
      bubble.classList.add('cp__bubble--empty');
      bubble.textContent = 'Skipped';
    } else if (q.dataset.kind === 'paragraph') {
      bubble.textContent = valueOf(q.dataset.question).trim();
    } else if (q.dataset.kind === 'people') {
      var list = el('ul', 'cp__people');
      people(q).forEach(function (p) {
        var li = el('li');
        li.appendChild(el('b', '', p.name || p.email || 'No name'));
        li.appendChild(el('span', '', p.territory || 'No territory yet'));
        if (p.digest) li.appendChild(el('i', '', 'Notifications on'));
        list.appendChild(li);
      });
      bubble.appendChild(list);
    } else {
      var chips = el('ul', 'cp__chips');
      q.querySelectorAll('input:checked').forEach(function (i) {
        var other = i.value === 'other' && q.querySelector('.ts__other').value.trim();
        chips.appendChild(el('li', '', other ? 'Other: ' + other : i.dataset.label));
      });
      bubble.appendChild(chips);
    }
    wrap.appendChild(bubble);
    var tools = el('p', 'cp__tools');
    if (filled(q) && !answered(q)) tools.appendChild(el('span', 'cp__warn', q.dataset.kind === 'people' ? 'Add a name and territory' : 'Fill in "Other"'));
    var edit = button('cp__edit', filled(q) ? 'Edit' : 'Answer', function () { go(index); });
    edit.setAttribute('aria-label', (filled(q) ? 'Edit answer to question ' : 'Answer question ') + q.dataset.number);
    tools.appendChild(edit);
    wrap.appendChild(tools);
    return wrap;
  }

  function ending() {
    var m = el('div', 'cp__ask');
    var left = missing();
    m.appendChild(el('p', 'cp__question', left.length
      ? 'That is the last question. ' + left.length + (left.length === 1 ? ' answer is' : ' answers are') + ' still open.'
      : 'All set. Your AI coworkers have what they need to start.'));
    m.appendChild(el('p', 'cp__help', 'You can edit any answer above. Changes save automatically, and everyone on your team sees the same answers.'));
    if (left.length) {
      var list = el('div', 'cp__open');
      left.forEach(function (q) {
        list.appendChild(button('cp__openitem', q.dataset.number + '. ' + q.dataset.title, function () { go(questions.indexOf(q)); }));
      });
      m.appendChild(list);
    }
    return m;
  }

  // Everything up to the frontier, plus later answers a teammate already gave; the open question always goes last.
  function draw() {
    thread.textContent = '';
    var done = required.length - missing().length;
    var hello = el('div', 'cp__ask');
    hello.appendChild(el('p', 'cp__question', done
      ? 'Welcome back. Your team has answered ' + done + ' of ' + required.length + ' questions.'
      : 'Welcome. Let’s set up BioLens for ' + root.dataset.company + '. It takes about 15 minutes, and you can stop any time.'));
    hello.appendChild(el('p', 'cp__help', review >= 0 ? 'Check your last answer below and confirm it, or change it first. You can edit any earlier one too.'
      : done ? 'Your answers are below. Edit any of them, or carry on where you left off.' : 'Answers save as you go.'));
    thread.appendChild(hello);
    var last = '';
    var past = function (q, i) {
      if (q.dataset.in !== last) thread.appendChild(divider(last = q.dataset.in));
      thread.appendChild(ask(q, false));
      thread.appendChild(reply(q, i));
    };
    questions.forEach(function (q, i) { if (i !== current && i < frontier) past(q, i); });
    var ahead = questions.filter(function (q, i) { return i !== current && i >= frontier && filled(q); });
    if (ahead.length) {
      thread.appendChild(el('p', 'cp__ahead', 'Your team has also answered these further on'));
      last = '';
      ahead.forEach(function (q) { past(q, questions.indexOf(q)); });
      last = '';
    }
    var q = questions[current];
    if (!q) { thread.appendChild(ending()); return; }
    var open = el('div', 'cp__now');
    open.dataset.now = '';
    if (current === review) open.appendChild(el('p', 'cp__divider', 'Your last answer · question ' + q.dataset.number));
    else if (current !== frontier) open.appendChild(el('p', 'cp__divider', 'Editing question ' + q.dataset.number));
    else if (q.dataset.in !== last) open.appendChild(divider(q.dataset.in));
    open.appendChild(ask(q, inSection(q.dataset.in)[0] === q));
    thread.appendChild(open);
  }

  function toBottom(smooth) {
    scroller.scrollTo({ top: scroller.scrollHeight, behavior: smooth && !calm ? 'smooth' : 'auto' });
  }

  // ---- the composer ----
  function compose() {
    var q = questions[current];
    composer.hidden = !q;
    if (!q) return;
    questions.forEach(function (other) { other.hidden = other !== q; });
    var editing = current !== frontier;
    var nav = navOf(q.dataset.in);
    $('[data-label]').textContent = nav.dataset.nav + ' · Question ' + q.dataset.number + ' of ' + questions.length;
    $('[data-hint]').textContent = (q.dataset.kind === 'paragraph' ? 'Enter to continue · Shift + Enter for a new line' : 'Enter to continue');
    $('[data-back]').hidden = current === 0 || editing;
    $('[data-skip]').hidden = editing;
    $('[data-send]').dataset.editing = editing;
    $('[data-send]').dataset.confirm = current === review;
    $('[data-send]').title = current === review ? 'Confirm this answer' : editing ? 'Done editing' : 'Continue';
    $('[data-send]').setAttribute('aria-label', $('[data-send]').title);
    $('[data-body]').scrollTop = 0;
  }

  function showVisual(key) {
    root.querySelectorAll('[data-visual]').forEach(function (v) { v.hidden = v.dataset.visual !== key; });
  }

  function update() {
    var q = questions[current] || questions[questions.length - 1];
    questions.forEach(function (item) { otherTexts(item).forEach(function (o) { o.box.hidden = !o.on; }); });
    var left = missing(), done = required.length - left.length;
    var index = navs.indexOf(navOf(q.dataset.in));
    $('[data-pill-name]').textContent = current === questions.length ? 'Review' : navs[index].dataset.nav;
    $('[data-pill-step]').textContent = current === questions.length ? '' : (index + 1) + ' of ' + navs.length;
    $('[data-ring]').style.setProperty('--p', Math.round(100 * done / required.length));
    $('[data-count]').textContent = done + ' of ' + required.length + ' answered';
    navs.forEach(function (n) {
      var need = inSection(n.dataset.section).filter(function (i) { return !('optional' in i.dataset); });
      var have = need.filter(answered).length;
      n.dataset.complete = need.length ? have === need.length : inSection(n.dataset.section).every(filled);
      n.querySelector('[data-nav-count]').textContent = need.length ? have + '/' + need.length : 'Optional';
      if (n.dataset.section === q.dataset.in) n.setAttribute('aria-current', 'step'); else n.removeAttribute('aria-current');
    });
    var shown = questions[current];
    var text = shown && shown.dataset.kind === 'paragraph' ? shown.querySelector('textarea') : null;
    $('[data-counter]').textContent = text ? text.value.length + ' / ' + text.maxLength : '';
    $('[data-send]').disabled = !!shown && !filled(shown) && current === frontier && !('optional' in shown.dataset);
  }

  function focusAnswer() {
    var q = questions[current];
    if (!q || !wide.matches) return;
    var target = q.querySelector('textarea, input:not([type="checkbox"]):not([type="radio"]):not([hidden])') || q.querySelector('input');
    if (target) target.focus({ preventScroll: true });
  }

  // Show a question. A new one arrives after a short "thinking" pause; going back to one is immediate.
  function go(index, pause) {
    clearTimeout(typing);
    save();
    if (index !== review) review = -1;
    current = index;
    var finish = function () {
      draw();
      compose();
      update();
      var q = questions[current];
      showVisual((q || questions[questions.length - 1]).dataset.in);
      toBottom(true);
      focusAnswer();
    };
    if (!pause || calm) return finish();
    draw();
    var now = thread.querySelector('[data-now]') || thread.lastElementChild;
    now.replaceChildren(el('div', 'cp__typing'));
    now.firstChild.innerHTML = '<span></span><span></span><span></span>';
    composer.dataset.waiting = 'true';
    toBottom(true);
    typing = setTimeout(function () { delete composer.dataset.waiting; finish(); }, 450);
  }

  function forward() {
    if (composer.dataset.waiting) return;
    // After an edit, go back to where the conversation was.
    if (current !== frontier) return go(frontier);
    frontier = current + 1;
    go(frontier, true);
  }

  // ---- saving: one request at a time, as on the form ----
  function status() {
    var text;
    if (problem) text = problem;
    else if (inFlight) text = 'Saving…';
    else if (dirty.size) text = 'Unsaved changes';
    else if (saved) {
      var at = new Date(saved.at);
      var day = at.toDateString() === new Date().toDateString() ? '' : at.toLocaleDateString([], { day: 'numeric', month: 'short' }) + ', ';
      text = 'Saved ' + day + at.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ' by ' + saved.by.split('@')[0];
    } else text = 'Answers save automatically';
    var s = $('[data-status]');
    s.textContent = text;
    s.dataset.state = problem ? 'error' : inFlight || dirty.size ? 'pending' : 'ok';
  }
  function save() {
    clearTimeout(timer);
    if (inFlight) return inFlight;
    if (!dirty.size) { status(); return Promise.resolve(true); }
    var names = Array.from(dirty), answers = {};
    names.forEach(function (n) { answers[n] = valueOf(n); });
    dirty.clear();
    var failed = function (message) {
      names.forEach(function (n) { dirty.add(n); });
      problem = message;
      return false;
    };
    inFlight = fetch(root.dataset.saveUrl, {
      method: 'POST', credentials: 'same-origin', redirect: 'manual', keepalive: true,
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
      body: JSON.stringify({ answers: answers })
    }).then(function (r) {
      if (r.type === 'opaqueredirect' || r.status === 403) return failed('Not saved: you are signed out. Copy any text you typed, then reload to sign in.');
      if (!r.ok) return failed('Not saved. We will try again shortly.');
      return r.json().then(function (data) { saved = data.saved; problem = ''; return true; });
    }).catch(function () {
      return failed('Not saved: no connection. We will try again shortly.');
    }).then(function (ok) {
      inFlight = null;
      status();
      if (ok && dirty.size) schedule();
      return ok;
    });
    status();
    return inFlight;
  }
  function schedule() { clearTimeout(timer); timer = setTimeout(save, DEBOUNCE); }
  function touched(name) {
    dirty.add(name);
    update();
    status();
    schedule();
    if (!questions[current]) draw();
  }

  // ---- events ----
  function changed(e) {
    if (e.target.name && e.target.closest('[data-question]')) touched(e.target.name);
  }
  composer.addEventListener('input', changed);
  composer.addEventListener('change', changed);
  composer.addEventListener('submit', function (e) { e.preventDefault(); if (!$('[data-send]').disabled) forward(); });
  composer.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' || e.shiftKey || e.isComposing || e.target.closest('button')) return;
    e.preventDefault();
    composer.requestSubmit();
  });
  $('[data-skip]').addEventListener('click', forward);
  $('[data-back]').addEventListener('click', function () { frontier = current - 1; go(frontier); });

  composer.addEventListener('click', function (e) {
    var add = e.target.closest('[data-add-person]'), remove = e.target.closest('[data-remove-person]');
    if (add) {
      var q = add.closest('[data-question]'), list = q.querySelector('[data-people]');
      list.appendChild(q.querySelector('[data-person-template]').content.cloneNode(true));
      list.lastElementChild.querySelector('input').focus();
      touched(q.dataset.question);
    }
    if (!remove) return;
    var row = remove.closest('[data-person]'), question = row.closest('[data-question]');
    var typed = Array.from(row.querySelectorAll('input:not([type="checkbox"])')).some(function (i) { return i.value.trim(); });
    if (typed && !remove.dataset.armed) {
      remove.dataset.armed = 'true';
      setTimeout(function () { delete remove.dataset.armed; }, 3000);
      return;
    }
    if (question.querySelectorAll('[data-person]').length > 1) row.remove();
    else row.querySelectorAll('input').forEach(function (i) { if (i.type === 'checkbox') i.checked = false; else i.value = ''; });
    touched(question.dataset.question);
  });

  // The rail scrolls to a section already in the conversation, otherwise starts it.
  navs.forEach(function (n) {
    n.addEventListener('click', function () {
      var key = n.dataset.section;
      var first = questions.findIndex(function (q) { return q.dataset.in === key; });
      var mark = thread.querySelector('[data-divider="' + key + '"]');
      if (!mark) { frontier = first; return go(first); }
      showVisual(key);
      mark.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
    });
  });

  // The example panel: open beside the chat on wide screens (remembered), a drawer on narrow ones.
  function setVisual(open, remember) {
    root.dataset.visualOpen = open;
    root.querySelectorAll('[data-visual-toggle]').forEach(function (b) { b.setAttribute('aria-expanded', open); });
    if (remember && wide.matches) try { localStorage.setItem('cp-visual', open ? '1' : '0'); } catch (e) {}
  }
  root.querySelectorAll('[data-visual-toggle]').forEach(function (b) {
    b.addEventListener('click', function () { setVisual(root.dataset.visualOpen !== 'true', true); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !wide.matches) setVisual(false); });
  function preferred() {
    var stored = null;
    try { stored = localStorage.getItem('cp-visual'); } catch (e) {}
    setVisual(wide.matches && stored !== '0');
  }
  wide.addEventListener('change', preferred);

  $('[data-logout]').addEventListener('submit', function (e) {
    if (!dirty.size && !inFlight) return;
    e.preventDefault();
    var form = e.target;
    Promise.resolve(inFlight).then(save).then(function (ok) { if (ok) form.submit(); });
  });
  setInterval(function () { if (dirty.size) save(); }, RETRY);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') save(); });
  window.addEventListener('beforeunload', function (e) {
    if (dirty.size || inFlight) { save(); e.preventDefault(); e.returnValue = ''; }
  });

  // Carry on at the first required question still open (or the end). Someone returning first gets the
  // answer just before that point, open to change, and confirms it to carry on.
  var open = missing()[0];
  current = frontier = open ? questions.indexOf(open) : questions.length;
  questions.forEach(function (q, i) { if (i < frontier && filled(q)) review = i; });
  if (review >= 0) current = review;
  preferred();
  status();
  go(current);
})();
