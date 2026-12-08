// Team setup questionnaire: tabs, progress and time left, and saving (Save button plus autosave).
(function () {
  var root = document.querySelector('[data-team-setup]');
  if (!root) return;
  var DEBOUNCE = 2000, RETRY = 20000;
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
  var questions = Array.from(root.querySelectorAll('[data-question]'));
  var panels = Array.from(root.querySelectorAll('[data-panel]'));
  var dirty = new Set(), timer = null, inFlight = null, problem = '';
  var saved = JSON.parse(document.getElementById('ts-saved').textContent);

  function valueOf(name) {
    var q = root.querySelector('[data-question="' + name + '"]');
    if (q && q.dataset.kind === 'params') {
      return Array.from(q.querySelectorAll('[data-params] [data-param]')).map(function (row) {
        return { name: row.querySelector('[data-param-name]').value, text: row.querySelector('[data-param-text]').value };
      });
    }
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

  // Each "Other" text box belongs to one option: the question's own, or the one ending a group.
  function otherTexts(q) {
    return Array.from(q.querySelectorAll('.ts__other')).map(function (box) {
      return { box: box, on: q.querySelector('input[value="' + box.dataset.otherFor + '"]').checked };
    });
  }

  // Answered means something is chosen, and every chosen "Other" has its text filled in.
  function answered(q) {
    var name = q.dataset.question, value = valueOf(name);
    if (q.dataset.kind === 'paragraph') return value.trim() !== '';
    if (q.dataset.kind === 'params') return value.some(function (p) { return p.text.trim(); });
    if (q.dataset.kind === 'people') return value.some(function (p) { return p.name.trim() && p.territory.trim(); });
    var chosen = [].concat(value).filter(Boolean);
    if (!chosen.length) return false;
    return otherTexts(q).every(function (o) { return !o.on || o.box.value.trim() !== ''; });
  }

  function timeLeft(seconds) {
    if (!seconds) return 'All questions answered';
    if (seconds < 60) return 'Under 1 min left';
    return 'About ' + Math.ceil(seconds / 60) + ' min left';
  }

  // Optional questions can be left blank, so they are not counted towards completion.
  var required = questions.filter(function (q) { return !('optional' in q.dataset); });

  function update() {
    var done = 0, left = 0;
    questions.forEach(function (q) {
      otherTexts(q).forEach(function (o) { o.box.hidden = !o.on; });
      var ok = answered(q);
      q.dataset.done = ok;
      if ('optional' in q.dataset) return;
      if (ok) done++; else left += Number(q.dataset.seconds);
    });
    root.querySelectorAll('[data-counter-for]').forEach(function (c) {
      c.textContent = root.querySelector('[name="' + c.dataset.counterFor + '"]').value.length + ' / ' + c.dataset.max;
    });
    var percent = Math.round(100 * done / required.length);
    root.querySelector('[data-percent]').textContent = percent + '%';
    root.querySelector('[data-count]').textContent = done + ' of ' + required.length + ' answered';
    root.querySelector('[data-time]').textContent = timeLeft(left);
    root.querySelector('[data-fill]').style.width = percent + '%';
    root.querySelector('[data-track]').setAttribute('aria-valuenow', percent);
    panels.forEach(function (p) {
      var qs = p.querySelectorAll('[data-question]:not([data-optional])');
      var tab = root.querySelector('[data-tab="' + p.dataset.panel + '"]');
      var n = p.querySelectorAll('[data-question][data-done="true"]:not([data-optional])').length;
      tab.dataset.complete = qs.length > 0 && n === qs.length;
      tab.querySelector('[data-tab-count]').textContent = qs.length ? n + '/' + qs.length : 'Optional';
    });
  }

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
    root.querySelectorAll('[data-status]').forEach(function (el) { el.textContent = text; el.dataset.state = problem ? 'error' : inFlight || dirty.size ? 'pending' : 'ok'; });
    root.querySelectorAll('[data-save]').forEach(function (b) { b.disabled = !!inFlight; });
  }

  // One request at a time; anything changed while it is in flight goes in the next one.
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
  }

  function addPerson(q) {
    var list = q.querySelector('[data-people]');
    list.appendChild(q.querySelector('[data-person-template]').content.cloneNode(true));
    list.lastElementChild.querySelector('input').focus();
    touched(q.dataset.question);
  }

  // The last row is emptied rather than removed, so there is always somewhere to type.
  function removePerson(row) {
    var q = row.closest('[data-question]');
    if (q.querySelectorAll('[data-person]').length > 1) row.remove();
    else row.querySelectorAll('input').forEach(function (i) { if (i.type === 'checkbox') i.checked = false; else i.value = ''; });
    touched(q.dataset.question);
  }

  function changed(e) {
    if (!e.target.name || !e.target.closest('[data-question]')) return;
    touched(e.target.name);
  }

  // Text boxes are as tall as what is in them. A box on a hidden tab has no height yet, so this runs again when a tab opens.
  function fit(box) {
    if (!box.offsetParent) return;
    var y = window.scrollY;
    box.style.height = 'auto';
    box.style.height = box.scrollHeight + box.offsetHeight - box.clientHeight + 'px';
    window.scrollTo(window.scrollX, y);  // measuring must not move the page
  }
  function fitAll() { root.querySelectorAll('.ts__text').forEach(fit); }

  function show(key, scroll) {
    if (!panels.some(function (p) { return p.dataset.panel === key; })) key = panels[0].dataset.panel;
    panels.forEach(function (p) { p.hidden = p.dataset.panel !== key; });
    root.querySelectorAll('[data-visual]').forEach(function (v) { v.hidden = v.dataset.visual !== key; });
    root.querySelectorAll('[data-tab]').forEach(function (t) {
      var on = t.dataset.tab === key;
      t.setAttribute('aria-selected', on);
      t.setAttribute('aria-pressed', on);
    });
    history.replaceState(null, '', '#' + key);
    fitAll();
    if (scroll) window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  root.addEventListener('input', function (e) { if (e.target.matches('.ts__text')) fit(e.target); });
  window.addEventListener('resize', fitAll);
  document.fonts.ready.then(fitAll);
  root.addEventListener('input', changed);
  root.addEventListener('change', changed);
  root.addEventListener('click', function (e) {
    var tab = e.target.closest('[data-tab]'), go = e.target.closest('[data-go]');
    if (tab) { save(); show(tab.dataset.tab); window.scrollTo(0, 0); }
    if (go) {
      var now = panels.findIndex(function (p) { return !p.hidden; });
      save();
      show(panels[now + Number(go.dataset.go)].dataset.panel, true);
    }
    if (e.target.closest('[data-save]')) save();
    var add = e.target.closest('[data-add-person]'), remove = e.target.closest('[data-remove-person]');
    if (add) addPerson(add.closest('[data-question]'));
    var addP = e.target.closest('[data-add-param]'), dropP = e.target.closest('[data-remove-param]');
    if (addP) {
      var host = addP.closest('[data-question]'), list = host.querySelector('[data-params]');
      list.appendChild(host.querySelector('[data-param-template]').content.cloneNode(true));
      list.lastElementChild.querySelector('input').focus();
      touched(host.dataset.question);
    }
    // A parameter with something written under it takes a second click.
    if (dropP) {
      var row = dropP.closest('[data-param]');
      if (row.querySelector('[data-param-text]').value.trim() && !dropP.dataset.armed) {
        dropP.dataset.armed = 'true';
        setTimeout(function () { delete dropP.dataset.armed; }, 3000);
      } else {
        var name = row.closest('[data-question]').dataset.question;
        row.remove();
        touched(name);
      }
    }
    // A row with something typed in it takes a second click, so one slip does not lose a person.
    if (remove) {
      var filled = Array.from(remove.closest('[data-person]').querySelectorAll('input:not([type="checkbox"])')).some(function (i) { return i.value.trim(); });
      if (filled && !remove.dataset.armed) {
        remove.dataset.armed = 'true';
        setTimeout(function () { delete remove.dataset.armed; }, 3000);
      } else {
        delete remove.dataset.armed;
        removePerson(remove.closest('[data-person]'));
      }
    }
  });
  // Signing out: save first.
  root.querySelector('[data-logout]').addEventListener('submit', function (e) {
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

  show(location.hash.slice(1));
  update();
  status();
})();
