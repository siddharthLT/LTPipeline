"""Daily people tagging: for each account above MIN_SCORE% that has people but no tags yet, ask an LLM (OpenAI, then Groq) to tag each person as
decision maker, champion, influencer, advisor or end user and to say who they likely report to, store both, and email a summary.
The people table sorts by the tags and the org chart draws the hierarchy. A tag with provider 'manual' keeps its role."""
import json
import os
import time
import urllib.error
import urllib.request

from .models import Account, PersonTag
from .insights import PROVIDERS

MIN_SCORE = 10
TIME_BUDGET = 45  # seconds a cron call may spend asking, so a slow day finishes inside the function limit
RANK = {'decision_maker': 0, 'champion': 1, 'influencer': 2, 'advisor': 3, 'end_user': 4}
LABEL = dict(PersonTag.ROLES)

SYSTEM = (
    "You tag the people we hold at one customer account of Lunartree, which sells BioLens (commercial intelligence for CDMOs, CROs and suppliers), "
    "and you place them in the company's likely reporting hierarchy.\n"
    "Tag every person with exactly one role:\n"
    "- decision_maker: the person who can sign. A CEO, CCO or other C-level commercial head, or the most senior person in the organisation. A founder or owner of a small company.\n"
    "- champion: an employee leading the conversation with us. Usually a VP, Head or Director in business development, sales, marketing, commercial or strategy.\n"
    "- influencer: an employee senior enough to sway the deal but not a direct commercial, marketing, BD or sales person. For example a CSO, CTO, CFO, COO, chief of quality or a board member.\n"
    "- advisor: someone outside the company, such as a consultant, scientific advisory board member, investor or introducer, who can open doors or give a view but cannot buy or use the product. "
    "Never an employee. If the tracker calls an outsider a champion, tag them advisor.\n"
    "- end_user: a manager or below, or anyone who would use the product day to day.\n"
    "A person with a role_fixed in the input has had their role set by a person: keep it and use it as given.\n"
    "Also give reports_to for every person: the exact name, from the list, of the person they most likely report to, or an empty string for the most senior person and for advisors. "
    "Infer it from titles and the tracker notes: C-level and founders sit at the top, VPs and Heads report to the C-level in their function (commercial to the CCO or CEO, finance to the CEO), "
    "directors to VPs or Heads in the same function, managers and specialists to the nearest senior person in their function. "
    "If a function has no senior person on the list, attach them to the most plausible senior person or the CEO. Everyone except the top person and advisors must report to someone, and nobody may report to themselves or in a loop. "
    "Use the account context. If the tracker already names a buyer, champion or users, follow it unless the title clearly contradicts it. "
    "A person can only have one role. Judge from title and context only; never invent facts. "
    'Reply with ONLY a JSON array, one object per person, in the same order: [{"name": "...", "role": "decision_maker|champion|influencer|advisor|end_user", "reports_to": "name or empty", "reason": "one short sentence"}].')


class NotConfigured(Exception):
    pass


def _complete(url, key, model, system, user):
    req = urllib.request.Request(
        url, data=json.dumps({'model': model, 'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode(),
        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key, 'User-Agent': 'pipelinetracker/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)['choices'][0]['message']['content'] or ''
    except urllib.error.HTTPError as e:
        raise RuntimeError('answered %s: %s' % (e.code, e.read()[:160].decode(errors='replace')))


def ask(system, user):
    """(text, provider) from OpenAI, or from Groq when OpenAI fails. Raises when neither works."""
    providers = [(n, u, next((os.environ[k] for k in keys if os.environ.get(k)), ''), os.environ.get(m, d)) for n, u, keys, m, d in PROVIDERS]
    providers = [p for p in providers if p[2]]
    if not providers:
        raise NotConfigured('Neither OPENAI_KEY nor GROQ_KEY is set')
    errors = []
    for name, url, key, model in providers:
        try:
            return _complete(url, key, model, system, user), name
        except Exception as e:
            errors.append('%s %s' % (name, e))
    raise RuntimeError('; '.join(errors))


def parse(text, names):
    """{lower-cased name: (role, reason, reports_to key)} for the names we sent. Ignores anything else the model added; None when nothing usable came back.
    reports_to is the lower-cased name of someone on the list, or '' (self and unknown names are dropped; loops are broken later by clean_tree)."""
    start, end = text.find('['), text.rfind(']')
    if start < 0 or end < start:
        return None
    try:
        items = json.loads(text[start:end + 1])
    except ValueError:
        return None
    wanted = {n.lower() for n in names}
    out = {}
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        key, role = str(it.get('name', '')).strip().lower(), str(it.get('role', '')).strip().lower().replace(' ', '_')
        boss = str(it.get('reports_to') or '').strip().lower()
        if key in wanted and role in RANK:
            out[key] = (role, str(it.get('reason', '')).strip()[:400], boss if boss in wanted and boss != key else '')
    return out or None


def clean_tree(bosses, roles):
    """Break loops and keep advisors outside the hierarchy. bosses {key: boss key}, roles {key: role}. Returns the cleaned {key: boss key}."""
    out = {k: ('' if roles.get(k) == 'advisor' or roles.get(b) == 'advisor' else b) for k, b in bosses.items()}
    for k in out:
        seen, cur = {k}, out[k]
        while cur:
            if cur in seen:  # a loop: cut it at this person, who becomes a top
                out[k] = ''
                break
            seen.add(cur)
            cur = out.get(cur, '')
    return out


def context(account, rows):
    """What the model sees: the account and the people we hold. Business context only."""
    fields = ('segment', 'deal_value', 'sales_marketing_team', 'what_they_do', 'who_they_service', 'icp', 'buyer', 'champion', 'users', 'blockers', 'next_action', 'why_buy')
    return json.dumps({
        'account': account.name, 'probability_percent': account.score, 'stage': account.furthest_stage_name,
        'tracker': {f: str(getattr(account, f))[:500] for f in fields if getattr(account, f, None) not in (None, '')},
        'people': [dict({'name': r['name'], 'title': (r['title'] or '')[:300], 'role_in_tracker': r['role'] or ''}, **({'role_fixed': r['fixed']} if r.get('fixed') else {})) for r in rows]}, ensure_ascii=False)


def pending():
    """Accounts above MIN_SCORE% with people on record that have no tags yet, or whose people the AI has not placed in the hierarchy yet. Best score first."""
    from .views import people_table
    out = []
    for a in Account.objects.all():
        if a.score > MIN_SCORE and (not a.person_tags.exists() or a.person_tags.filter(placed=False).exists()):
            rows = people_table(a)
            if rows:
                out.append((a, rows))
    return sorted(out, key=lambda x: (-x[0].score, x[0].name.lower()))


def tag_account(account, rows):
    """Ask, store and return [(name, title, role, reason, reports_to name)] for one account. Roles set by a person (provider 'manual') are kept; the hierarchy is still placed.
    Raises when the model gives nothing usable."""
    manual = {t.key: t for t in account.person_tags.filter(provider='manual')}
    rows = [dict(r, fixed=LABEL[manual[r['name'].lower()].role]) if r['name'].lower() in manual else r for r in rows]
    text, provider = ask(SYSTEM, context(account, rows))
    got = parse(text, [r['name'] for r in rows])
    if not got:
        raise RuntimeError('%s returned no usable tags' % provider)
    roles = {k: (manual[k].role if k in manual else v[0]) for k, v in got.items()}
    bosses = clean_tree({k: v[2] for k, v in got.items()}, roles)
    names = {r['name'].lower(): r['name'] for r in rows}
    done = []
    for r in rows:
        key = r['name'].lower()
        hit = got.get(key)
        if not hit:
            continue
        defaults = {'name': r['name'], 'reports_to': bosses.get(key, ''), 'placed': True}
        if key in manual:
            role, reason = manual[key].role, manual[key].reason
        else:
            role, reason = roles[key], hit[1]
            defaults.update(role=role, reason=reason, provider=provider)
        PersonTag.objects.update_or_create(account=account, key=key, defaults=defaults)
        done.append((r['name'], r['title'] or '', role, reason, names.get(bosses.get(key, ''), '')))
    return done


def run(deadline=None, notify=True):
    """Tag every pending account inside the time budget, then email what happened. Returns {'tagged': {...}, 'failed': {...}, 'left': n}."""
    stop = time.time() + (TIME_BUDGET if deadline is None else deadline)
    tagged, failed, queue = {}, {}, pending()
    left = 0
    for i, (a, rows) in enumerate(queue):
        if time.time() > stop:
            left = len(queue) - i
            break
        try:
            tagged[a.name] = tag_account(a, rows)
        except NotConfigured as e:
            failed[a.name] = str(e)
            left = len(queue) - i - 1
            break
        except Exception as e:
            failed[a.name] = str(e)[:300]
    emailed = _email(tagged, failed, left) if notify and (tagged or failed) else ''
    return {'tagged': {k: len(v) for k, v in tagged.items()}, 'failed': failed, 'left': left, 'email': emailed}


def _email(tagged, failed, left):
    """Send the summary to PEOPLE_TAG_EMAIL (set in the environment). Returns 'sent', or why it was not."""
    from . import digest_email
    from django.utils.html import escape as e
    to = os.environ.get('PEOPLE_TAG_EMAIL', '').strip()
    if not to:
        return 'PEOPLE_TAG_EMAIL is not set'
    n = sum(len(v) for v in tagged.values())
    subject = ('People tags: %d people tagged across %d account%s' % (n, len(tagged), '' if len(tagged) == 1 else 's')) if tagged else \
        'People tags: could not tag %d account%s' % (len(failed), '' if len(failed) == 1 else 's')
    html, text = ['<div style="font-family:Arial,sans-serif;color:#292D2E;max-width:640px">'], []
    for name, people in tagged.items():
        html.append('<h3 style="margin:18px 0 6px">%s</h3><table style="border-collapse:collapse;width:100%%;font-size:14px">' % e(name))
        text += ['', name]
        for pname, title, role, reason, boss in sorted(people, key=lambda p: RANK[p[2]]):
            html.append('<tr><td style="padding:4px 8px 4px 0;border-bottom:1px solid #D8DDDE"><b>%s</b><br><span style="color:#5D6668">%s</span></td>'
                        '<td style="padding:4px 0;border-bottom:1px solid #D8DDDE;white-space:nowrap;vertical-align:top;color:#035F62"><b>%s</b>%s</td></tr>' % (
                            e(pname), e(title[:90]), LABEL[role], ('<br><span style="color:#5D6668">reports to %s</span>' % e(boss)) if boss else ''))
            text.append('- %s (%s): %s%s. %s' % (pname, title[:90] or 'no title', LABEL[role], (', reports to ' + boss) if boss else '', reason))
        html.append('</table>')
    if failed:
        html.append('<h3 style="margin:18px 0 6px">Could not tag</h3><ul>' + ''.join('<li>%s: %s</li>' % (e(k), e(v)) for k, v in failed.items()) + '</ul>')
        text += ['', 'Could not tag:'] + ['- %s: %s' % kv for kv in failed.items()]
    if left:
        html.append('<p style="color:#5D6668">%d more account%s will be done on the next run.</p>' % (left, '' if left == 1 else 's'))
        text.append('%d more accounts will be done on the next run.' % left)
    html.append('<p style="color:#5D6668;font-size:12px">Tags and the likely reporting lines show in the People table and the org chart on each account page.</p></div>')
    try:
        digest_email.send(to, subject, '\n'.join(html), '\n'.join(text))
    except digest_email.SendError as err:
        return 'ERROR: %s' % err
    return 'sent'
