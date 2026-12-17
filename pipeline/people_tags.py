"""Daily people tagging: for each account above MIN_SCORE% that has people but no tags yet, ask an LLM (OpenAI, then Groq) to tag each person as
decision maker, champion, influencer or end user, store the tags, and email a summary. The people table then sorts by these tags."""
import json
import os
import time
import urllib.error
import urllib.request

from .models import Account, PersonTag
from .insights import PROVIDERS

MIN_SCORE = 10
TIME_BUDGET = 45  # seconds a cron call may spend asking, so a slow day finishes inside the function limit
RANK = {'decision_maker': 0, 'champion': 1, 'influencer': 2, 'end_user': 3}
LABEL = dict(PersonTag.ROLES)

SYSTEM = (
    "You tag the people we hold at one customer account of Lunartree, which sells BioLens (commercial intelligence for CDMOs, CROs and suppliers). "
    "Tag every person with exactly one role:\n"
    "- decision_maker: the person who can sign. A CEO, CCO or other C-level commercial head, or the most senior person in the organisation. A founder or owner of a small company.\n"
    "- champion: the person leading the conversation with us. Usually a VP, Head or Director in business development, sales, marketing, commercial or strategy.\n"
    "- influencer: senior enough to sway the deal but not a direct commercial, marketing, BD or sales person. For example a CSO, CTO, CFO, COO, chief of quality or a board member.\n"
    "- end_user: a manager or below, or anyone who would use the product day to day.\n"
    "Use the account context. If the tracker already names a buyer, champion or users, follow it unless the title clearly contradicts it. "
    "A person can only have one role. Judge from title and context only; never invent facts. "
    'Reply with ONLY a JSON array, one object per person, in the same order: [{"name": "...", "role": "decision_maker|champion|influencer|end_user", "reason": "one short sentence"}].')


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
    """{lower-cased name: (role, reason)} for the names we sent. Ignores anything else the model added; None when nothing usable came back."""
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
        if key in wanted and role in RANK:
            out[key] = (role, str(it.get('reason', '')).strip()[:400])
    return out or None


def context(account, rows):
    """What the model sees: the account and the people we hold. Business context only."""
    fields = ('segment', 'deal_value', 'sales_marketing_team', 'what_they_do', 'who_they_service', 'icp', 'buyer', 'champion', 'users', 'blockers', 'next_action', 'why_buy')
    return json.dumps({
        'account': account.name, 'probability_percent': account.score, 'stage': account.furthest_stage_name,
        'tracker': {f: str(getattr(account, f))[:500] for f in fields if getattr(account, f, None) not in (None, '')},
        'people': [{'name': r['name'], 'title': r['title'] or '', 'role_in_tracker': r['role'] or ''} for r in rows]}, ensure_ascii=False)


def pending():
    """Accounts above MIN_SCORE% with people on record and no tags yet, best score first."""
    from .views import people_table
    out = []
    for a in Account.objects.all():
        if a.score > MIN_SCORE and not a.person_tags.exists():
            rows = people_table(a)
            if rows:
                out.append((a, rows))
    return sorted(out, key=lambda x: (-x[0].score, x[0].name.lower()))


def tag_account(account, rows):
    """Ask, store and return [(name, title, role, reason)] for one account. Raises when the model gives nothing usable."""
    text, provider = ask(SYSTEM, context(account, rows))
    got = parse(text, [r['name'] for r in rows])
    if not got:
        raise RuntimeError('%s returned no usable tags' % provider)
    done = []
    for r in rows:
        hit = got.get(r['name'].lower())
        if not hit:
            continue
        PersonTag.objects.update_or_create(account=account, key=r['name'].lower(),
                                           defaults={'name': r['name'], 'role': hit[0], 'reason': hit[1], 'provider': provider})
        done.append((r['name'], r['title'] or '', hit[0], hit[1]))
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
        for pname, title, role, reason in sorted(people, key=lambda p: RANK[p[2]]):
            html.append('<tr><td style="padding:4px 8px 4px 0;border-bottom:1px solid #D8DDDE"><b>%s</b><br><span style="color:#5D6668">%s</span></td>'
                        '<td style="padding:4px 0;border-bottom:1px solid #D8DDDE;white-space:nowrap;vertical-align:top;color:#035F62"><b>%s</b></td></tr>' % (e(pname), e(title), LABEL[role]))
            text.append('- %s (%s): %s. %s' % (pname, title or 'no title', LABEL[role], reason))
        html.append('</table>')
    if failed:
        html.append('<h3 style="margin:18px 0 6px">Could not tag</h3><ul>' + ''.join('<li>%s: %s</li>' % (e(k), e(v)) for k, v in failed.items()) + '</ul>')
        text += ['', 'Could not tag:'] + ['- %s: %s' % kv for kv in failed.items()]
    if left:
        html.append('<p style="color:#5D6668">%d more account%s will be done on the next run.</p>' % (left, '' if left == 1 else 's'))
        text.append('%d more accounts will be done on the next run.' % left)
    html.append('<p style="color:#5D6668;font-size:12px">Tags show in the People table on each account page, sorted decision makers first.</p></div>')
    try:
        digest_email.send(to, subject, '\n'.join(html), '\n'.join(text))
    except digest_email.SendError as err:
        return 'ERROR: %s' % err
    return 'sent'
