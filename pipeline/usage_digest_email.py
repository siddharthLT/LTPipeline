"""The daily usage digest email: what client users did in BioLens in the last 24 hours and the last 7 days, with the sessions worth watching.

Email clients drop SVG, scripts and most CSS, so every chart and session thumbnail here is built from tables and coloured cells.
The daily cron sends to the active UsageDigestRecipient rows (managed in the admin). The 24 hour figures are rolling; the weekly
figures and chart use the last 7 complete calendar days in IST, so a bar labelled Friday is Friday.
"""
import datetime
import os
import time
from collections import defaultdict
from html import escape

from . import posthog
from .digest_email import FONT, INK, INK_2, INK_3, LINE, TEAL, TEAL_50, SendError, _button, _pill, send
from .models import Account, UsageDigestRecipient

NIGHT, TEAL_MARK, TEAL_300, TEAL_200, ORANGE = '#02393B', '#078E93', '#67C8CC', '#A9EBEE', '#DC5800'
UP, DOWN = '#067647', '#B42318'
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
KEY_SESSIONS, PER_ACCOUNT, TOP_ACCOUNTS, SLOTS = 4, 2, 8, 24
LABELS = dict(posthog.ACTIONS + posthog.EXTRAS)
AI_EVENT = 'chat:user_message_submit'
PERSONAL_DOMAINS = {'gmail.com', 'googlemail.com', 'outlook.com', 'hotmail.com', 'live.com', 'yahoo.com', 'icloud.com', 'proton.me', 'protonmail.com'}


def usage_url():
    return os.environ.get('USAGE_DIGEST_URL', 'https://usage.lunartreedata.live').rstrip('/')


def pipeline_url():
    return (os.environ.get('DIGEST_BASE_URL') or os.environ.get('PIPELINE_URL') or 'https://pipeline.lunartreedata.live').rstrip('/')


def event_rows():
    """[(ago, back, email, name, event, n)]. ago: rolling 24 hour windows before now, 0 the latest. back: calendar days before today in IST,
    0 being today. 15 days, so there are 14 complete calendar days: the week and the one before it."""
    events = posthog.ALL_EVENTS + ['$pageview', '$rageclick']
    q = ("SELECT intDiv(dateDiff('second', timestamp, now()), 86400) AS ago, "
         "dateDiff('day', toDate(toTimeZone(timestamp, 'Asia/Kolkata')), toDate(toTimeZone(now(), 'Asia/Kolkata'))) AS back, "
         "person.properties.email AS email, "
         "any(person.properties.name), event, count() FROM events WHERE %s AND event IN (%s) "
         "GROUP BY ago, back, email, event LIMIT 50000" % (posthog._where(15), posthog._in(events)))
    return [tuple(r) for _, rows in posthog.hql_all(q) for r in rows]


def gather(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    accounts = list(Account.objects.prefetch_related('stage_progress'))
    data = build(event_rows(), posthog.recordings(15), accounts, now)
    data['jtbd'] = jtbd_section()
    return data


def jtbd_section():
    """What clients (100% in the tracker) have asked for: the open requirements per account and how many clients want each JTBD."""
    from .jtbd_views import jtbd_demand, open_client_requirements
    rows, _ = jtbd_demand()
    asked = [r for r in rows if r['c']]
    return {'open': open_client_requirements(), 'chart': asked, 'top': max([r['c'] for r in asked] + [1])}


def build(rows, recordings, accounts, now):
    """The report's numbers from raw event rows and recordings. No network, so it can be tested."""
    by_domain = posthog.by_domain_of(accounts)

    def org(email):
        a = posthog.match_account(email, by_domain)
        if a:
            return a.name, a
        domain = posthog.domain_of(email)
        return ('%s (personal email)' % email.split('@')[0] if domain in PERSONAL_DOMAINS else domain), None

    def bucket():
        return {'users': set(), 'actions': 0, 'ai': 0, 'sessions': 0, 'rage': 0}

    today = now.astimezone(IST).date()
    days = [bucket() for _ in range(2)]        # rolling: the latest 24 hours and the 24 before
    calendar = [bucket() for _ in range(15)]   # by IST date: [1..7] is this week, [8..14] the week before
    orgs, week_orgs, names = {}, {}, {}
    seen, week_days = defaultdict(set), defaultdict(set)  # per org: rolling windows, and calendar days, with activity
    for ago, back, email, name, event, n in rows:
        ago, back = int(ago), int(back)
        if name:
            names[email] = name
        label, account = org(email)
        acts = n if event in posthog.ACTION_EVENTS else 0
        this_week = 1 <= back <= 7
        spans = ([days[ago]] if 0 <= ago < 2 else []) + ([calendar[back]] if 1 <= back <= 14 else [])
        for d in spans:
            d['users'].add(email)
            d['actions'] += acts
            d['ai'] += n if event == AI_EVENT else 0
            d['rage'] += n if event == '$rageclick' else 0
        if 0 <= ago < 7:
            seen[label].add(ago)
        if this_week:
            week_days[label].add(back)
        for table, wanted in ((orgs, ago == 0), (week_orgs, this_week)):  # the same tally for the latest day and for the week
            if not wanted:
                continue
            o = table.setdefault(label, {'name': label, 'account': account, 'users': set(), 'actions': 0, 'ai': 0, 'pages': 0,
                                         'rage': 0, 'did': defaultdict(int)})
            o['users'].add(email)
            o['actions'] += acts
            o['ai'] += n if event == AI_EVENT else 0
            o['pages'] += n if event == '$pageview' else 0
            o['rage'] += n if event == '$rageclick' else 0
            if event in LABELS:
                o['did'][LABELS[event]] += n

    sessions = []
    for r in recordings:
        ago = int((now - r['start']).total_seconds() // 86400)
        back = (today - r['start'].astimezone(IST).date()).days
        if 0 <= ago < 2:
            days[ago]['sessions'] += 1
        if 1 <= back <= 14:
            calendar[back]['sessions'] += 1
        if ago == 0:
            label, account = org(r['email'])
            sessions.append(dict(r, org=label, account=account))

    def worth(s):
        return 5 * len(s['did']) + s['active'] / 120 + 3 * min(s['rage'], 3)

    picked, per_org = [], defaultdict(int)
    for s in sorted(sessions, key=worth, reverse=True):
        if len(picked) < KEY_SESSIONS and per_org[s['org']] < PER_ACCOUNT and (s['active'] >= 30 or s['did']):
            picked.append(s)
            per_org[s['org']] += 1

    def rank(table):
        return sorted(table.values(), key=lambda o: (-o['actions'], -o['ai'], -o['pages'], o['name']))

    ranked = rank(orgs)
    for label, o in week_orgs.items():
        o['active_days'] = len(week_days[label])
    quiet = sorted(label for label, when in seen.items() if 0 not in when and 1 not in when)
    week = []
    for back in range(7, 0, -1):
        date = today - datetime.timedelta(days=back)
        week.append({'label': date.strftime('%a'), 'date': date, 'actions': calendar[back]['actions'],
                     'users': len(calendar[back]['users']), 'latest': back == 1})

    def stat(key):
        value, before = days[0][key], days[1][key]
        if key == 'users':
            value, before = len(value), len(before)
        return {'value': value, 'delta': value - before}

    def week_stat(key):
        def total(span):
            if key == 'users':
                return len(set().union(*(d['users'] for d in span)))  # one person counts once however many days they came
            return sum(d[key] for d in span)
        value = total(calendar[1:8])
        return {'value': value, 'delta': value - total(calendar[8:15])}

    keys = ('users', 'sessions', 'actions', 'ai')
    return {'today': today, 'now': now, 'stats': {k: stat(k) for k in keys},
            'week_stats': {k: week_stat(k) for k in keys}, 'week_accounts': rank(week_orgs),
            'accounts': ranked, 'sessions': picked, 'week': week, 'quiet': quiet, 'names': names,
            'rage': days[0]['rage'], 'highlights': _highlights(ranked, days, quiet)}


def _lower(label):
    """'Emails sent' -> 'emails sent', leaving 'DM lists' and 'AI chats' alone."""
    return label if label[:2].isupper() else label[0].lower() + label[1:]


def _date(d):
    return d.strftime('%a %-d %b')


def _plural(n, word, many=None):
    return '%d %s' % (n, word if n == 1 else (many or word + 's'))


def _highlights(ranked, days, quiet):
    """Up to four short, factual lines: (text, needs_attention)."""
    if not ranked:
        return [('No client activity in the last 24 hours.', True)]
    out = []
    top = ranked[0]
    out.append(('%s led with %s from %s.' % (top['name'], _plural(top['actions'], 'action'), _plural(len(top['users']), 'person', 'people')), False))
    did = defaultdict(int)
    for o in ranked:
        for label, n in o['did'].items():
            did[label] += n
    outcomes = [(label, did[label]) for label in ('Emails sent', 'DM lists downloaded', 'DMs added', 'Reports downloaded') if did[label]]
    if outcomes:
        out.append(('Value moments: %s.' % ', '.join('%d %s' % (n, _lower(label)) for label, n in outcomes), False))
    frustrated = [o for o in ranked if o['rage']]
    if frustrated:
        out.append(('Rage clicks at %s. Worth watching the replay.' % ', '.join('%s (%d)' % (o['name'], o['rage']) for o in frustrated[:3]), True))
    if quiet:
        more = len(quiet) - 3
        out.append(('Gone quiet for 2 days after being active this week: %s%s.' % (', '.join(quiet[:3]), ' and %d more' % more if more > 0 else ''), True))
    return out


# ---- HTML ----

def _eyebrow(text, title):
    return ('<tr><td style="padding:26px 32px 12px;font-family:%s;"><div style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:%s;">%s</div>'
            '<div style="font-size:20px;font-weight:700;color:%s;margin-top:6px;">%s</div></td></tr>' % (FONT, TEAL, escape(text), INK, escape(title)))


def _stat(s, label):
    delta = s['delta']
    change = ('<span style="color:%s;">&#9650; %d</span>' % (UP, delta) if delta > 0 else
              '<span style="color:%s;">&#9660; %d</span>' % (DOWN, -delta) if delta < 0 else '<span style="color:%s;">no change</span>' % INK_3)
    return ('<td width="25%%" style="padding:0 4px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="background:%s;border-radius:12px;"><tr>'
            '<td align="center" style="padding:15px 4px;font-family:%s;"><div style="font-size:28px;font-weight:700;color:%s;line-height:1;">%d</div>'
            '<div style="font-size:11px;color:%s;margin-top:6px;font-weight:600;">%s</div><div style="font-size:11px;margin-top:4px;">%s</div></td></tr></table></td>'
            % (TEAL_50, FONT, TEAL, s['value'], INK_2, label, change))


def _chart(week):
    peak = max([d['actions'] for d in week] + [1])
    cols = []
    for d in week:
        h = max(3, round(96 * d['actions'] / peak))
        cols.append('<td width="14%%" valign="bottom" align="center" style="font-family:%s;">'
                    '<div style="font-size:12px;font-weight:700;color:%s;padding-bottom:4px;">%d</div>'
                    '<table role="presentation" width="70%%" cellpadding="0" cellspacing="0"><tr><td height="%d" bgcolor="%s" style="height:%dpx;border-radius:5px 5px 0 0;font-size:0;line-height:0;">&nbsp;</td></tr></table></td>'
                    % (FONT, TEAL if d['latest'] else INK_2, d['actions'], h, TEAL if d['latest'] else TEAL_200, h))
    labels = ''.join('<td align="center" style="padding-top:6px;border-top:1px solid %s;font-size:11px;color:%s;font-family:%s;font-weight:%d;">%s<br><span style="color:%s;font-weight:400;">%s</span></td>'
                     % (LINE, INK if d['latest'] else INK_2, FONT, 700 if d['latest'] else 500, '%s %d' % (d['label'], d['date'].day), INK_3, '%d visited' % d['users']) for d in week)
    return '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0"><tr>%s</tr><tr>%s</tr></table>' % (''.join(cols), labels)


def _duration(seconds):
    return '%d:%02d' % divmod(int(seconds), 60) if seconds < 3600 else '%dh %02dm' % (seconds // 3600, seconds % 3600 // 60)


def _timeline(marks):
    """The session left to right in equal slots, each coloured by the most notable thing that happened in it."""
    colour = {'rage': ORANGE, 'act': TEAL_300, 'ai': '#FFFFFF', 'view': TEAL_MARK, 'nav': '#2A6769'}
    rank = posthog.MARK_RANK
    slots = [None] * SLOTS
    for m in marks:
        i = min(SLOTS - 1, int(m['at'] / 100 * SLOTS))
        if slots[i] is None or rank[m['kind']] > rank[slots[i]]:
            slots[i] = m['kind']
    cells = ''.join('<td style="padding:0 1px;"><div style="height:14px;border-radius:2px;background:%s;font-size:0;line-height:0;">&nbsp;</div></td>'
                    % colour.get(kind, '#0F4A4C') for kind in slots)
    return '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="table-layout:fixed;"><tr>%s</tr></table>' % cells


def _thumbnail(s):
    path = ' &rsaquo; '.join(escape(a) for a in s['areas'][:2]) or 'BioLens'
    dots = ''.join('<span style="display:inline-block;width:6px;height:6px;border-radius:3px;background:%s;margin-right:3px;"></span>' % c for c in ('#3F7779', '#3F7779', '#3F7779'))
    return ('<a href="%(url)s" style="text-decoration:none;display:block;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" bgcolor="%(night)s" style="background:%(night)s;border-radius:10px;font-family:%(font)s;">'
            '<tr><td style="padding:9px 11px 0;">%(dots)s</td></tr>'
            '<tr><td style="padding:6px 11px 0;font-size:10px;color:%(teal200)s;height:26px;line-height:13px;" valign="top">%(path)s</td></tr>'
            '<tr><td align="center" style="padding:6px 0;"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td width="40" height="40" align="center" valign="middle" bgcolor="#FFFFFF" '
            'style="width:40px;height:40px;border-radius:20px;background:#FFFFFF;color:%(teal)s;font-size:15px;line-height:40px;">&#9654;</td></tr></table></td></tr>'
            '<tr><td align="right" style="padding:0 11px 5px;font-size:11px;font-weight:700;color:#FFFFFF;">%(dur)s</td></tr>'
            '<tr><td style="padding:0 9px 10px;">%(line)s</td></tr></table></a>'
            % {'url': escape(s['url']), 'night': NIGHT, 'font': FONT, 'dots': dots, 'teal200': TEAL_200, 'path': path, 'teal': TEAL,
               'dur': _duration(s['dur']) + ' long', 'line': _timeline(s['marks'])})


def _session_card(s):
    chips = ' '.join(_pill(escape(d), TEAL_50, TEAL) for d in s['did'][:3]) or _pill('Browsing', '#F2F4F4', INK_2)
    if s['rage']:
        chips += ' ' + _pill(_plural(s['rage'], 'rage click'), '#FFF1E8', '#9A3E00')
    when = s['start'].astimezone(IST).strftime('%-d %b, %H:%M IST')
    return ('<tr><td style="padding:0 0 12px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="border:1px solid %(line)s;border-radius:14px;"><tr>'
            '<td class="stack" width="210" valign="top" style="width:210px;padding:10px;">%(thumb)s</td>'
            '<td class="stack" valign="middle" style="padding:12px 14px 12px 6px;font-family:%(font)s;">'
            '<div style="font-size:15px;font-weight:700;color:%(ink)s;">%(org)s</div>'
            '<div style="font-size:12px;color:%(ink2)s;margin-top:2px;">%(who)s &middot; %(when)s &middot; %(active)s active</div>'
            '<div style="margin-top:9px;line-height:2.1;">%(chips)s</div>'
            '<div style="margin-top:8px;"><a href="%(url)s" style="font-size:12px;font-weight:700;color:%(teal)s;">Watch replay &rarr;</a></div></td></tr></table></td></tr>'
            % {'line': LINE, 'thumb': _thumbnail(s), 'font': FONT, 'ink': INK, 'ink2': INK_2, 'org': escape(s['org']),
               'who': escape(s['name'] or s['email']), 'when': when, 'active': _duration(s['active']), 'chips': chips,
               'url': escape(s['url']), 'teal': TEAL})


def _account_row(o, peak, names):
    did = ', '.join('%d %s' % (n, _lower(label)) for label, n in sorted(o['did'].items(), key=lambda x: -x[1])[:3]) or _plural(o['pages'], 'page view')
    people = sorted({names.get(e) or e for e in o['users']})
    who = ', '.join(people[:3]) + (' +%d' % (len(people) - 3) if len(people) > 3 else '')
    if o.get('show_days'):
        did = 'Active %s of 7 days &middot; %s' % (o['active_days'], escape(did))
    else:
        did = escape(did)
    title = escape(o['name'])
    if o['account']:
        title = '<a href="%s/accounts/%d/" style="color:%s;text-decoration:none;">%s</a>' % (escape(pipeline_url()), o['account'].pk, INK, title)
    width = max(2, round(100 * o['actions'] / peak)) if o['actions'] else 0
    bar = ('<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" bgcolor="%s" style="background:%s;border-radius:4px;"><tr>'
           % (TEAL_50, TEAL_50) +
           ('<td width="%d%%" height="7" bgcolor="%s" style="height:7px;border-radius:4px;font-size:0;line-height:0;">&nbsp;</td>' % (width, TEAL_MARK) if width else '') +
           ('<td height="7" style="height:7px;font-size:0;line-height:0;">&nbsp;</td>' if width < 100 else '') + '</tr></table>')
    return ('<tr><td style="padding:11px 0;border-bottom:1px solid %(line)s;font-family:%(font)s;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0"><tr>'
            '<td style="font-size:14px;font-weight:700;color:%(ink)s;">%(title)s</td>'
            '<td align="right" style="font-size:14px;font-weight:700;color:%(teal)s;white-space:nowrap;">%(acts)s</td></tr>'
            '<tr><td colspan="2" style="padding:7px 0 6px;">%(bar)s</td></tr>'
            '<tr><td colspan="2" style="font-size:12px;color:%(ink2)s;line-height:1.5;">%(who)s<br>%(did)s</td></tr></table></td></tr>'
            % {'line': LINE, 'font': FONT, 'ink': INK, 'ink2': INK_2, 'teal': TEAL, 'title': title, 'acts': _plural(o['actions'], 'action'),
               'bar': bar, 'who': escape(who), 'did': did})


def _outline_button(href, label):
    return ('<a href="%s" style="display:inline-block;background:#FFFFFF;color:%s;border:1px solid %s;border-radius:999px;padding:6px 14px;font-size:12px;'
            'font-weight:600;text-decoration:none;font-family:%s;white-space:nowrap;">%s</a>' % (escape(href), TEAL, TEAL, FONT, escape(label)))


def _jtbd_html(j):
    """Client JTBD work, the first thing in the email: how much is open, each client's open requirements with a Mark complete button each,
    then the demand chart. Tables and coloured cells only."""
    if not j:
        return ''
    base = pipeline_url()
    n_open = sum(len(r) for _, r in j['open'])
    tile = lambda n, label, color=TEAL: ('<td width="33%%" style="padding:0 4px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="background:%s;border-radius:12px;"><tr>'
                                          '<td align="center" style="padding:14px 6px;font-family:%s;"><div style="font-size:28px;font-weight:700;color:%s;line-height:1;">%s</div>'
                                          '<div style="font-size:11px;color:%s;margin-top:6px;font-weight:600;">%s</div></td></tr></table></td>' % (TEAL_50, FONT, color, n, INK_2, label))
    out = ['<tr><td style="padding:26px 32px 0;font-family:%s;"><div style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:%s;">'
           '<span style="display:inline-block;width:7px;height:7px;border-radius:50%%;background:%s;margin-right:7px;"></span>Clients &middot; needs you</div>'
           '<div style="font-size:22px;font-weight:700;color:%s;margin-top:6px;">JTBD work still open</div>'
           '<div style="font-size:13px;color:%s;margin-top:4px;line-height:1.45;">What clients asked for that we have not marked complete. Each button opens that account&rsquo;s JTBD section.</div></td></tr>'
           % (FONT, TEAL, ORANGE, INK, INK_2),
           '<tr><td style="padding:16px 28px 4px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0"><tr>%s%s%s</tr></table></td></tr>'
           % (tile(n_open, 'open requirements', ORANGE if n_open else TEAL), tile(len(j['open']), 'clients with open work'), tile(len(j['chart']), 'JTBDs clients want'))]
    cards = []
    for a, reqs in j['open']:
        link = '%s/accounts/%d/#t-jtbd' % (base, a.pk)
        rows = ''.join(
            '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="border-top:1px solid %s;"><tr>'
            '<td valign="top" style="padding:11px 14px 11px 0;font-family:%s;"><div style="font-size:13px;color:%s;line-height:1.45;">%s</div>'
            '<div style="font-size:11px;color:%s;margin-top:4px;line-height:1.5;">%s</div></td>'
            '<td valign="middle" align="right" style="padding:11px 0;">%s</td></tr></table>'
            % (LINE, FONT, INK, escape(' '.join(r.requirement.split())[:220]), TEAL,
               ' &middot; '.join('<b>J%d</b> %s' % (x.number, escape(x.name)) for x in r.jtbds.all()), _outline_button(link, 'Mark complete'))
            for r in reqs)
        cards.append(
            '<tr><td style="padding:0 0 12px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="border:1px solid %s;border-left:4px solid %s;border-radius:12px;"><tr>'
            '<td style="padding:14px 16px 3px;font-family:%s;"><div style="font-size:16px;font-weight:700;color:%s;margin-bottom:9px;">%s'
            '&nbsp;<span style="display:inline-block;background:#FFF1E8;color:#A23B00;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700;vertical-align:2px;">%d open</span></div>%s</td></tr></table></td></tr>'
            % (LINE, ORANGE, FONT, INK, escape(a.name), len(reqs), rows))
    out.append('<tr><td style="padding:14px 32px 4px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0">%s</table></td></tr>'
               % (''.join(cards) or '<tr><td style="padding:10px 0;font-size:14px;color:%s;font-family:%s;">Nothing open: every client requirement is marked complete.</td></tr>' % (INK_2, FONT)))
    bars = []
    for r in j['chart']:
        w = max(round(100 * r['c'] / j['top']), 4)
        bars.append(
            '<tr><td style="padding:6px 8px 6px 0;font-family:%s;font-size:12px;color:%s;width:42%%;line-height:1.35;"><span style="color:%s;font-weight:700;">%d</span>&nbsp; %s</td>'
            '<td style="padding:6px 0;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="background:#EDF2F2;border-radius:5px;"><tr>'
            '<td width="%d%%" style="background:%s;border-radius:5px;height:14px;font-size:0;line-height:0;">&nbsp;</td><td style="font-size:0;line-height:0;">&nbsp;</td></tr></table></td>'
            '<td width="26" align="right" style="padding:6px 0 6px 8px;font-family:%s;font-size:13px;font-weight:700;color:%s;">%d</td></tr>'
            % (FONT, INK, INK_2, r['jtbd'].number, escape(r['jtbd'].name), w, TEAL, FONT, INK, r['c']))
    out.append('<tr><td style="padding:22px 32px 0;font-family:%s;"><div style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:%s;">Clients &middot; demand</div>'
               '<div style="font-size:20px;font-weight:700;color:%s;margin-top:6px;">JTBD priority</div>'
               '<div style="font-size:13px;color:%s;margin-top:4px;">Clients asking for each job, most wanted first. A client is an account at 100%% in the pipeline tracker.</div></td></tr>' % (FONT, TEAL, INK, INK_2))
    out.append('<tr><td style="padding:10px 32px 18px;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0">%s</table></td></tr>'
               % (''.join(bars) or '<tr><td style="padding:10px 0;font-size:14px;color:%s;font-family:%s;">No client has tied a requirement to a JTBD yet.</td></tr>' % (INK_2, FONT)))
    out.append('<tr><td style="padding:0 32px;"><div style="height:1px;background:%s;font-size:0;line-height:0;">&nbsp;</div></td></tr>' % LINE)
    return ''.join(out)


def render(data, name=''):
    """(subject, html, text)."""
    stats, today = data['stats'], data['today']
    subject = 'Usage digest · %s, %s · %s' % (_plural(stats['users']['value'], 'user'), _plural(stats['actions']['value'], 'action'), today.strftime('%b %-d'))

    highlights = ''.join(
        '<tr><td width="18" valign="top" style="padding:5px 0;"><div style="width:8px;height:8px;border-radius:4px;background:%s;margin-top:6px;font-size:0;">&nbsp;</div></td>'
        '<td style="padding:5px 0;font-size:14px;line-height:1.5;color:%s;font-family:%s;">%s</td></tr>' % (ORANGE if attention else TEAL_MARK, INK, FONT, escape(text))
        for text, attention in data['highlights'])
    sessions = ''.join(_session_card(s) for s in data['sessions']) or (
        '<tr><td style="padding:6px 0 12px;font-size:14px;color:%s;font-family:%s;">No sessions worth a look in the last 24 hours.</td></tr>' % (INK_2, FONT))
    shown = data['accounts'][:TOP_ACCOUNTS]
    peak = max([o['actions'] for o in shown] + [1])
    accounts = ''.join(_account_row(o, peak, data['names']) for o in shown) or (
        '<tr><td style="padding:6px 0;font-size:14px;color:%s;font-family:%s;">No account was active.</td></tr>' % (INK_2, FONT))
    more = len(data['accounts']) - len(shown)
    week_shown = data['week_accounts'][:TOP_ACCOUNTS]
    week_peak = max([o['actions'] for o in week_shown] + [1])
    week_accounts = ''.join(_account_row(dict(o, show_days=True), week_peak, data['names']) for o in week_shown) or (
        '<tr><td style="padding:6px 0;font-size:14px;color:%s;font-family:%s;">No account was active.</td></tr>' % (INK_2, FONT))
    week_more = len(data['week_accounts']) - len(week_shown)

    def tiles(s):
        return ''.join(['<tr>', _stat(s['users'], 'active users'), _stat(s['sessions'], 'sessions'),
                        _stat(s['actions'], 'actions'), _stat(s['ai'], 'AI chats'), '</tr>'])

    def note(text, pad='8px 32px 0'):
        return '<tr><td align="center" style="padding:%s;font-size:11px;color:%s;font-family:%s;">%s</td></tr>' % (pad, INK_3, FONT, text)

    def overflow(n):
        return '<tr><td style="padding:2px 32px 0;font-size:12px;color:%s;font-family:%s;">+ %d more on the usage page</td></tr>' % (INK_2, FONT, n) if n > 0 else ''

    def block(inner, pad='0 32px 6px'):
        return '<tr><td style="padding:%s;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0">%s</table></td></tr>' % (pad, inner)

    jtbd_html = _jtbd_html(data.get('jtbd'))
    legend = ''.join('<span style="white-space:nowrap;margin-right:12px;"><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:%s;border:1px solid %s;"></span> %s</span>'
                     % (c, LINE, label) for c, label in ((TEAL_300, 'Action'), ('#FFFFFF', 'AI chat'), (TEAL_MARK, 'Company viewed'), (ORANGE, 'Rage click')))
    body = ''.join([
        jtbd_html,
        _eyebrow('Product usage', 'Last 24 hours'), block(tiles(stats), '0 28px'),
        note('Last 24 hours. Arrows compare with the 24 hours before.'),
        _eyebrow('Start here', 'What matters today'), block(highlights),
        _eyebrow('Last 7 days', '%s to %s' % (_date(data['week'][0]['date']), _date(data['week'][-1]['date']))), block(tiles(data['week_stats']), '0 28px'),
        note('Arrows compare with the 7 days before.'),
        '<tr><td style="padding:22px 32px 6px;">%s</td></tr>' % _chart(data['week']),
        note('Bars are actions taken each day (IST). "Visited" counts everyone who opened the product, with or without an action.', '0 32px'),
        '<tr><td style="padding:22px 32px 0;font-size:14px;font-weight:700;color:%s;font-family:%s;">Accounts this week</td></tr>' % (INK, FONT),
        block(week_accounts), overflow(week_more),
        _eyebrow('Worth watching', 'Key sessions today'), block(sessions),
        '<tr><td style="padding:0 32px;font-size:11px;color:%s;font-family:%s;">The strip under each thumbnail is the session from start to end. %s</td></tr>' % (INK_2, FONT, legend),
        _eyebrow('Last 24 hours', 'Active accounts today'), block(accounts), overflow(more),
        '<tr><td align="center" style="padding:22px 32px 34px;">%s</td></tr>' % _button(usage_url() + '/usage/', 'Open product usage'),
    ])
    hello = 'Hi %s, here is BioLens usage' % escape(name.split()[0]) if name else 'BioLens usage'
    html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="color-scheme" content="light"><title>%(subject)s</title>'
            '<style>@media (max-width:520px){.stack{display:block!important;width:auto!important;padding:10px!important}}</style></head>'
            '<body style="margin:0;padding:0;background:#F4F7F7;"><div style="display:none;max-height:0;overflow:hidden;opacity:0;">%(pre)s</div>'
            '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="background:#F4F7F7;"><tr><td align="center" style="padding:28px 12px;">'
            '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%%;max-width:600px;background:#FFFFFF;border-radius:18px;overflow:hidden;border:1px solid %(line)s;">'
            '<tr><td style="background:%(teal)s;padding:30px 32px 26px;font-family:%(font)s;">'
            '<div style="font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:%(teal200)s;">Lunartree &middot; Usage digest</div>'
            '<div style="font-size:28px;font-weight:700;color:#FFFFFF;margin-top:8px;line-height:1.2;">%(hello)s</div>'
            '<div style="font-size:14px;color:#D7F3F4;margin-top:6px;">%(date)s &middot; last 24 hours and last 7 days</div></td></tr>%(body)s'
            '<tr><td style="background:%(tint)s;padding:16px 32px;font-family:%(font)s;font-size:11px;color:%(ink2)s;line-height:1.5;">'
            'Lunartree internal. Client users only (Lunartree addresses are left out), from PostHog. Contains client names: please do not forward outside the team.</td></tr>'
            '</table></td></tr></table></body></html>') % {
        'subject': escape(subject), 'pre': escape(data['highlights'][0][0]), 'line': LINE, 'teal': TEAL, 'teal200': TEAL_200, 'font': FONT,
        'hello': hello, 'date': today.strftime('%A, %B %-d'), 'body': body, 'tint': TEAL_50, 'ink2': INK_2}

    lines = ['Usage digest · %s · last 24 hours' % today.strftime('%A, %b %-d'), '',
             '%d active users, %d sessions, %d actions, %d AI chats' % tuple(stats[k]['value'] for k in ('users', 'sessions', 'actions', 'ai')), '']
    lines += ['- ' + text for text, _ in data['highlights']]
    lines += ['', 'Last 7 days (%s to %s)' % (_date(data['week'][0]['date']), _date(data['week'][-1]['date'])), '%d active users, %d sessions, %d actions, %d AI chats' % tuple(data['week_stats'][k]['value'] for k in ('users', 'sessions', 'actions', 'ai'))]
    lines += ['- %s: %s, active %d of 7 days' % (o['name'], _plural(o['actions'], 'action'), o['active_days']) for o in data['week_accounts'][:TOP_ACCOUNTS]]
    lines += ['', 'Key sessions'] + ['- %s, %s (%s): %s %s' % (s['org'], s['name'] or s['email'], _duration(s['dur']), s['title'], s['url']) for s in data['sessions']]
    lines += ['', 'Active accounts'] + ['- %s: %s' % (o['name'], _plural(o['actions'], 'action')) for o in shown]
    j = data.get('jtbd')
    if j:
        lines += ['', 'Client JTBD work still open']
        for a, reqs in j['open']:
            lines += ['- %s (%d open), mark complete at %s/accounts/%d/#t-jtbd' % (a.name, len(reqs), pipeline_url(), a.pk)] + ['    * ' + ' '.join(r.requirement.split())[:110] for r in reqs]
        lines += ['', 'JTBD priority (clients asking)'] + ['- J%d %s: %d' % (r['jtbd'].number, r['jtbd'].name, r['c']) for r in j['chart']]
    lines += ['', 'Open product usage: %s/usage/' % usage_url()]
    return subject, html, '\n'.join(lines)


def send_usage_digest(emails, data=None, subject_prefix=''):
    """Send to exactly these addresses. Returns [(email, id or error)]."""
    data = data or gather()
    out = []
    for i, email in enumerate(emails):
        if i:
            time.sleep(0.6)  # Resend allows about two requests a second
        subject, html, text = render(data)
        try:
            out.append((email, send(email, subject_prefix + subject, html, text)))
        except SendError as e:
            out.append((email, 'ERROR: %s' % e))
    return out


def send_daily(now=None):
    """The cron's job: one email to each active recipient who has not had today's. Returns [(email, id or error)]."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    today = now.astimezone(IST).date()
    due = [r for r in UsageDigestRecipient.objects.filter(active=True) if r.last_sent_on != today]
    if not due:
        return []
    results = send_usage_digest([r.email for r in due], data=gather(now))
    sent = [email for email, result in results if not str(result).startswith('ERROR')]
    UsageDigestRecipient.objects.filter(email__in=sent).update(last_sent_on=today)
    return results
