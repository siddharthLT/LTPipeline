"""Daily people tagging: for each account above MIN_SCORE% that has people but no tags yet, ask an LLM (OpenAI, then Groq) to tag each person as
decision maker, champion, influencer, advisor or end user and to say who they likely report to, store both, and email a summary.
The people table sorts by the tags and the org chart draws the hierarchy. A tag with provider 'manual' keeps its role."""
import json
import os
import re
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
    "and you place them in the company's likely reporting hierarchy. Work through every person in this order.\n\n"
    "STEP 1. Is the person outside the company? Someone the tracker or meetings describe as external, or who works at another firm (a consultant, scientific advisory board member, investor, introducer), is an advisor, "
    "even if the tracker calls them a champion. An advisor can open doors but cannot buy or use the product. Never tag an outsider as anything else. A job title that merely contains the word consultant (for example Business Development Manager and Scientific Consultant) is an employee, not an outsider.\n\n"
    "STEP 2. Read the seniority from the TITLE only. The tracker boxes (buyer, champion, users) tell you who someone is to us, not how senior they are, "
    "and being listed as a user never makes a director or VP an end user.\n"
    "- Level 0: C-level (CEO, CCO, CFO, CTO, CSO, COO, CIO, CLO, chief of anything), president, founder, owner, managing director, general manager, chairman, board member.\n"
    "- Level 1: SVP, VP, Head of, Director, Senior Director, Executive Director.\n"
    "- Level 2: Associate or Assistant Director, Deputy Manager, Manager, Lead, Specialist, Analyst, Scientist and anything below.\n\n"
    "STEP 3. Pick the role.\n"
    "- decision_maker: the people who can sign. The CEO (or the president, or the founder-owner of a small company) and the chief commercial or business officer (CCO, CBO) are decision makers, "
    "so a CEO or CCO is never an influencer. Other chiefs (CFO, CTO, CSO, COO, CIO, CLO, chief of quality) are NOT decision makers: they are influencers. "
    "At most two decision makers: the CEO and the CCO. If several people hold a CEO title (a group and its subsidiaries, or one who has stepped down), only the one named as buyer in the tracker, "
    "or the one who runs the account's own company, is the decision maker; the other CEOs are influencers. "
    "A tracker buyer who is below C-level is the person who buys day to day: tag them by their title and function (champion if commercial, otherwise influencer), not decision maker, when a CEO is on the list.\n"
    "- champion: the one or two people actually leading the conversation with us. NEVER more than two, and never everyone in sales. "
    "Choose by evidence: the tracker's champion box, or whoever organised or led our meetings. That person is the champion at any seniority. "
    "If nothing shows who leads, pick the one or two level 1 employees whose job would use market and account intelligence most (business development, strategy, commercial excellence, marketing, portfolio, growth), "
    "most senior first, and write 'probable champion' in the reason. A regional, divisional or product-line sales head is not a champion unless the evidence says so, "
    "and nobody outside the part of the business the tracker says we serve (see segment, who_they_service and icp) is a champion. "
    "Someone who has left or is leaving is not a champion; tag them by title and say so in the reason.\n"
    "- influencer: every other employee at level 0 or level 1 who is not a decision maker or champion: CFO, CTO, CSO, COO, CIO, chief of quality, heads of project management, operations, science, IT or finance, "
    "board members, and senior sales, marketing or BD leaders who are not leading the conversation. They are senior enough to sway the deal.\n"
    "- end_user: level 2 people, and anyone who would use the product day to day. Never a level 0 or level 1 person.\n"
    "A person has exactly one role. A role_fixed in the input was set by a person: keep it and use it as given.\n\n"
    "STEP 4. reports_to. Give the exact name, copied from the list, of the person this one most likely reports to, or an empty string for the most senior person and for advisors. "
    "The CEO or top person has none. Chiefs and founders report to the CEO. A VP or Head reports to the chief of their function (commercial to the CCO or CEO, finance to the CEO). "
    "A Director reports to a VP or Head in the same function, a manager or specialist to the nearest senior person in their function. "
    "If a function has no senior person on the list, attach the person to the CEO or the most senior person. Use any reporting line the tracker or meetings state. "
    "Nobody reports to themselves, to an advisor, or in a loop. Some names in the list are fragments of notes, not people: tag them from the text as best you can but never make one anyone's boss.\n\n"
    "EVIDENCE. The input has the account's tracker notes, our recent meetings (who attended, what landed) and the people list. "
    "role_in_tracker is what the buyer, champion or users box says, which is evidence of the role to us. role_in_company_map comes from the Company Map and is weak. "
    "Judge only from title and what is written; never invent facts. "
    'Reply with ONLY a JSON array, one object per person, in the same order: [{"name": "...", "role": "decision_maker|champion|influencer|advisor|end_user", "reports_to": "name or empty", "reason": "one short sentence that cites the title or the evidence"}].')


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
    """What the model sees: the account, our recent meetings and the people we hold. Business context only."""
    fields = ('segment', 'deal_value', 'sales_marketing_team', 'what_they_do', 'who_they_service', 'icp', 'buyer', 'champion', 'users', 'blockers', 'next_action', 'why_buy')
    meetings = [{'title': m.title, 'date': str(m.held_on or ''), 'attendees': (m.who or '')[:400], 'what_landed': (m.landed or '')[:300]}
                for m in account.meetings.all()[:4]]
    people = []
    for r in rows:
        p = {'name': r['name'], 'title': (r['title'] or '')[:300]}
        if r['role']:
            p['role_in_tracker' if r.get('named') else 'role_in_company_map'] = r['role']
        if r.get('fixed'):
            p['role_fixed'] = r['fixed']
        people.append(p)
    return json.dumps({
        'account': account.name, 'probability_percent': account.score, 'stage': account.furthest_stage_name,
        'tracker': {f: str(getattr(account, f))[:500] for f in fields if getattr(account, f, None) not in (None, '')},
        'meetings': meetings, 'people': people}, ensure_ascii=False)


MAX_CHAMPIONS = 2


def _champion_rank(r):
    """Lower is a stronger champion: named in the tracker's champion box, then its buyer box, then BD, strategy or marketing titles, then sales; then more senior first."""
    role, t = (r.get('role') or '').lower(), (r.get('title') or '').lower()
    tier = 0 if re.search(r'svp|vice president|\\bvp\\b|head of', t) else 1
    if r.get('named') and 'champion' in role:
        return (0, tier)
    if r.get('named') and 'buyer' in role:
        return (1, tier)
    if re.search(r'business development|\\bbd\\b|strateg|commercial excellence|marketing|growth|portfolio|insight', t):
        return (2, tier)
    return (3, tier)


_TOP = r'\bchief\b|\bc[a-z]o\b|\bceo\b|president|founder|owner|managing director|general manager|chairman|board'
_SENIOR = r'(?<!associate )(?<!assoc\. )(?<!assoc )(?<!assistant )(?<!deputy )\b(svp|vp|vice president|head of|director)\b'
_SIGNER = r'\bceo\b|chief executive|president|founder|owner|managing director|general manager|chief commercial|chief business|\bcco\b|\bcbo\b'


def guard(role, title, buyer_named):
    """The rules the model must follow, enforced after it answers. Returns (role, note); note is '' when nothing changed.
    A senior title is never an end user; only a signing title is a decision maker unless the tracker names the person as buyer."""
    t = (title or '').lower()
    if role == 'end_user' and re.search(_TOP, t) or role == 'end_user' and re.search(_SENIOR, t) and not re.search(r'assoc|assistant|deputy', t):
        return 'influencer', 'senior title, so not an end user'
    if role == 'decision_maker' and not buyer_named and re.search(_TOP, t) and not re.search(_SIGNER, t):
        return 'influencer', 'not a signing title'
    return role, ''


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
    named_buyer = {r['name'].lower() for r in rows if r.get('named') and 'buyer' in (r['role'] or '').lower()}
    notes = {}
    for r in rows:
        k = r['name'].lower()
        if k in got and k not in manual:
            new, note = guard(got[k][0], r['title'], k in named_buyer)
            if note:
                got[k] = (new, (got[k][1] + ' (Rule: %s.)' % note).strip(), got[k][2])
    titles = {r['name'].lower(): r['title'] or '' for r in rows}
    rowmap = {r['name'].lower(): r for r in rows}
    for k, v in list(got.items()):  # level-2 titles never sign, unless the tracker names them as buyer; CCOs are always decision makers
        t = titles.get(k, '').lower()
        if k not in manual and k not in named_buyer and v[0] == 'decision_maker' and not re.search(_TOP, t) and not re.search(_SENIOR, t):
            got[k] = ('end_user', v[1] + ' (Rule: a manager level title does not sign.)', v[2])
        elif k not in manual and v[0] in ('influencer', 'champion', 'end_user') and re.search(r'chief commercial|chief business|\bcco\b|\bcbo\b', t) and not re.search(r'vice|deputy|assistant|associate', t):
            got[k] = ('decision_maker', v[1] + ' (Rule: the CCO is a decision maker.)', v[2])
    if not any(v[0] == 'decision_maker' and re.search(r'\bceo\b|chief executive', titles.get(k, '').lower()) for k, v in got.items()):
        ceo = next((k for k, v in got.items() if k not in manual and re.search(r'\bceo\b|chief executive', titles.get(k, '').lower())
                    and not re.search(r'vice|deputy|assistant|associate|former', titles.get(k, '').lower())), None)
        if ceo:  # nobody holds the CEO's seat: the first CEO on the list does
            got[ceo] = ('decision_maker', got[ceo][1] + ' (Rule: the CEO is a decision maker.)', got[ceo][2])
    keep = MAX_CHAMPIONS - sum(1 for t in manual.values() if t.role == 'champion')
    champs = sorted((k for k, v in got.items() if v[0] == 'champion' and k not in manual), key=lambda k: _champion_rank(rowmap[k]))
    for k in champs[max(keep, 0):]:  # a champion leads the conversation: keep the best-evidenced two, the rest are influencers
        got[k] = ('influencer', got[k][1] + ' (Rule: at most two champions; senior and relevant, not leading the conversation.)', got[k][2])
    roles = {k: (manual[k].role if k in manual else v[0]) for k, v in got.items()}
    bosses = clean_tree({k: v[2] for k, v in got.items()}, roles)
    names = {r['name'].lower(): r['name'] for r in rows}
    account.person_tags.exclude(key__in=list(names)).exclude(provider='manual').delete()  # people who are no longer in the table (a note fragment, someone removed)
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
