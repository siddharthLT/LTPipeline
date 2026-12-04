"""The demo: a guided walkthrough of BioLens with its own sidebar, a demo view and the steps of each segment on the right."""
import math
import re
import unicodedata
import zlib

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.template import TemplateDoesNotExist
from django.template.loader import get_template

from .guide_content import GUIDE, INTRO as GUIDE_INTRO
from .demo_content import BIOLENS_URL, BY_SLUG, CUSTOMER, SEGMENTS
from . import demo_insights as ins
from .demo_rfp import MEMO as RFP_MEMO, OPP as RFP_OPP, POST as RFP_POST, REQS as RFP_REQS, ROUTES as RFP_ROUTES
from .demo_crm import CONTACTS as CRM_CONTACTS, EXISTING as CRM_EXISTING, LOGOS as CRM_LOGOS, NEW_ACCOUNTS, STAGES as CRM_STAGES
from .demo_conferences import CALENDAR, CONFERENCES, CPHI_COMPANIES, YEAR
from .demo_data import COMPANIES, DECISION_MAKERS, PROMPTS
from .demo_molecules import MOLECULES
from .demo_signals import NEWSLETTER, NEW_PIPELINE, SIGNAL_COMPANIES

RING_R = 11.5  # radius of the company-fit ring, in the 32px icon


def _decorate(c):
    """A demo company with what the page needs to draw it: a fit ring (green, with a red arc for each criterion not met)."""
    circ = 2 * math.pi * RING_R
    n = len(c['fit'])
    seg = circ / n
    met = sum(1 for f in c['fit'] if f['ok'])
    return dict(c, met=met, total=n, fit_level='strong' if met == n else 'partial', initial=c['name'][:1].upper(),
                arcs=[{'dash': round(seg, 2), 'gap': round(circ - seg, 2), 'off': round(-i * seg, 2)}  # a red arc for each criterion not met
                      for i, f in enumerate(c['fit']) if not f['ok']],
                mods='|'.join(c['modalities']))


def _search_fit(c, seed):
    """How alike a company is to the kind you described in the search: a second ring, out of five (illustrative)."""
    total = 5
    met = [5, 4, 5, 3, 4, 5, 4][seed % 7]
    circ = 2 * math.pi * RING_R
    seg = circ / total
    return dict(c, sf_met=met, sf_total=total,
                sf_arcs=[{'dash': round(seg, 2), 'gap': round(circ - seg, 2), 'off': round(-i * seg, 2)} for i in range(met, total)])


SUFFIX = re.compile(r'^(m\.?d\.?|ph\.?d\.?|mba|dr\.?|jr\.?|sr\.?|ii|iii)$', re.I)


def _slug(text):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower())


def _short(name):
    """'Avenzo Therapeutics, Inc.' -> 'Avenzo': the name without its legal ending or a generic last word."""
    name = re.sub(r',?\s+(Inc|LLC|Ltd|AG|GmbH)\.?$', '', name, flags=re.I)
    return re.sub(r'\s+(Therapeutics|Biosciences|Bioscience|Biopharma|Biopharmaceuticals|Pharmaceuticals|Pharma)$', '', name, flags=re.I)


def _modality(mods):
    """The modality to write about: the first antibody-type one if there is one, in plain lower case."""
    pick = next((m for m in mods if 'antibody' in m.lower()), mods[0] if mods else 'biologics')
    if 'adc' in pick.lower():
        return 'ADC'
    return re.sub(r'\s*\(.*?\)', '', pick).strip().lower()


def _plural(word):
    return word[:-1] + 'ies' if word.endswith('y') else word + 's'


# Each draft is shaped by the person's title (what they are likely to care about), then varied in wording by a stable pick per person,
# so no two emails read the same. Only facts in the export are used: name, title, company, modalities.
ANGLES = [
    (r'cmc|manufactur|operations|supply|process|technical operations|quality', 'cmc'),
    (r'chief executive|ceo|founder|president|chair|chief', 'leader'),
    (r'clinical', 'clinical'),
    (r'research|scien|discovery|biolog|preclinical|r&d|translational|chief scientific', 'research'),
    (r'business|develop(ment)? officer|alliance|partner|commercial|licens', 'bd'),
    (r'financ|legal|cfo|counsel|procure', 'finance'),
]
HOOKS = {
    'cmc': ['Getting {mod} programs into dependable clinical supply usually comes down to the cell line behind them.',
            'For {mod} programs, a cell line that scales cleanly saves a lot of rework at tech transfer.',
            'Expression titer and clone stability tend to decide how smoothly a {mod} program moves into GMP.'],
    'leader': ['Early cell-line decisions tend to set the timeline and cost of getting {mod} programs to the clinic.',
               'As {short} advances its {mod} pipeline, the cell line is one of the few choices that is hard to undo later.',
               'Most {mod} teams we talk to want the cell-line step off their critical path.'],
    'clinical': ['Clinical supply for {mod} programs depends on a cell line that is ready when the trial is.',
                 'A delay in cell-line development can hold up first-in-human supply for a {mod} program.',
                 'Having clinical material on schedule for {mod} programs starts with the cell line.'],
    'research': ['Moving a {mod} candidate from discovery to something developable often hinges on how well it expresses.',
                 'Some {mod} candidates look great in research but turn out hard to express at scale.',
                 'Early expression data can show quickly whether a {mod} lead is ready to progress.'],
    'bd': ['Partnering a {mod} asset goes more smoothly when the manufacturing story is already solid.',
           'Partners and licensees tend to ask early how a {mod} program will be manufactured.',
           'A de-risked cell line makes a {mod} program easier to talk about with partners.'],
    'finance': ['Cell-line development is one of the lines in a {mod} budget that can be fixed up front.',
                'Predictable timelines and no royalties make the cost of a {mod} program easier to plan.',
                'Royalty-free cell lines keep the long-term cost of a {mod} program simple.'],
    'default': ['As the {mod} programs advance, expression and cell-line development can become part of the path to clinical supply.',
                'For {mod} programs, the cell line is an early choice with long consequences.',
                'Cell-line development often sits quietly on the critical path of a {mod} program.'],
}
OFFERS = [
    'we develop CHO and HEK cell lines for complex biologics, including {mods}, with contractually guaranteed timelines and yields and no royalties.',
    'our team builds CHO and HEK cell lines for complex biologics such as {mods}. Timelines and yields are contractually guaranteed, and there are no royalties.',
    'we specialise in CHO and HEK cell-line development for complex biologics, {mods} included. We guarantee timelines and yields in the contract and charge no royalties.',
]
EXTRA = [
    ' We can support the path from cell-line development through cGMP master cell banking and process transfer.',
    ' We can also take it on through master cell banking and hand over to your process team.',
    ' Work can continue through cGMP cell banking and process transfer when you are ready.',
]
ASKS = [
    'Would a 20-minute conversation be useful to compare approaches for {short}\u2019s {mod} work?',
    'Open to a short call this month to see whether this fits {short}\u2019s plans?',
    'Would it be worth a quick chat about how this could apply to {short}?',
    'Happy to share a few relevant case studies if that would be useful. Should I send them over?',
]
GREETS = ['Hi {first},', 'Hello {first},', '{first},', 'Dear {first},']
SIGNOFFS = ['Best,', 'Kind regards,', 'Thanks,', 'Best regards,']
SUBJECTS = [
    'Cell-line development for {short}\u2019s {mod} programs',
    '{short} and {mod} cell lines',
    'Question about {short}\u2019s {mod} manufacturing',
    'Guaranteed timelines for {short}\u2019s {mod} cell lines',
    'Supporting {short}\u2019s {mod} programs',
]
OBSERVATIONS = [
    '{short}\u2019s work on {mod} programs caught my attention.',
    'I have been following {short}\u2019s {mod} work.',
    'I came across {short} while looking at companies working on {mods}.',
    '{short} stood out among the {mod} developers I have been reading about.',
]


def _angle(title):
    t = title.lower()
    return next((name for pat, name in ANGLES if re.search(pat, t)), 'default')


def _draft(customer, company, person):
    """The email drafted for one person: the full version, and a shorter one for 'make shorter'."""
    short, mod = _short(company['name']), _modality(company['modalities'])
    seed = zlib.crc32((person['name'] + company['name']).encode())
    pick = lambda options, k=0: options[(seed >> (k * 3)) % len(options)]
    def fmt(text):
        out = text.format(first=person['name'].split()[0].rstrip(','), short=short, mod=mod, mods=_plural(mod))
        return re.sub(r'\ba (?=[aeiouAEIOU])', 'an ', out)
    hook = fmt(pick(HOOKS[_angle(person['title'])], 1))
    offer = fmt(pick(OFFERS, 2)) + pick(EXTRA, 3)
    ask, greet, sign = fmt(pick(ASKS, 4)), fmt(pick(GREETS, 5)), pick(SIGNOFFS, 6)
    return {
        'subject': fmt(pick(SUBJECTS, 7)),
        'body': '%s\n\n%s %s\n\nAt %s, %s\n\n%s\n\n%s' % (greet, fmt(pick(OBSERVATIONS, 8)), hook, customer, offer, ask, sign),
        'short': '%s\n\n%s At %s, %s\n\n%s\n\n%s' % (greet, fmt(pick(OBSERVATIONS, 8)), customer, fmt(pick(OFFERS, 2)), ask, sign),
    }


def _decision_makers():
    """The step 4 / 5 companies: every contact gets an id, a dummy email and LinkedIn address, and a drafted email."""
    out = []
    for c in DECISION_MAKERS:
        i, people = 0, []
        groups = []
        for g in c['groups']:
            tiers = []
            for t in g['tiers']:
                contacts = []
                for p in t['contacts']:
                    toks = [w for w in p['name'].replace(',', ' ').split() if not SUFFIX.match(w)]
                    first, last = _slug(toks[0]), _slug(toks[-1]) if len(toks) > 1 else ''
                    email = ('%s.%s@%s' % (first[:1], last, c['domain'])) if last else '%s@%s' % (first, c['domain'])
                    linkedin = 'linkedin.com/in/%s' % '-'.join(x for x in (first, last) if x)
                    person = dict(p, id=i, function=g['function'], email=email, linkedin=linkedin)
                    contacts.append(person)
                    people.append(dict(person, draft=_draft(CUSTOMER, c, person)))
                    i += 1
                tiers.append(dict(t, contacts=contacts))
            groups.append(dict(g, tiers=tiers))
        out.append(dict(c, groups=groups, people=people))
    return out


def _contacts_view(dms):
    """Step 4: one company, its decision makers as a flat list, and who on the team already knows a few of them."""
    i = max(range(len(dms)), key=lambda k: dms[k]['total'] if dms[k]['total'] <= 5 else 0)
    c = dms[i]
    people = []
    for n, p in enumerate(c['people'][:5]):
        people.append(dict(p, initials=p['initials'], co=i, connected=('Uday Ulhe' if n == 1 else 'Katie Kilgour' if n == 3 else None)))
    return {'co': i, 'name': c['name'], 'domain': c['domain'], 'country': c['country'], 'people': people}


def _signal_companies(dms):
    """Segment 2: each company with its signals (step 1) and everything the Copilot brief is made of (step 2)."""
    people = {d['name']: d['people'] for d in dms}
    out = []
    for c in SIGNAL_COMPANIES:
        contacts = [{'name': p['name'], 'title': p['title'], 'email': p['email']} for p in people.get(c['name'], [])[:3]]
        steps = ['Reading %d recent signals on %s' % (len(c['signals']), c['short']), 'Checking pipeline and clinical stage', 'Reviewing funding and financing',
                 'Scoring fit against %s\u2019s criteria' % CUSTOMER]
        if contacts:
            steps.append('Finding who to contact')
        steps.append('Drafting the brief')
        out.append(dict(c, contacts=contacts, steps=steps, met=sum(1 for f in c['fit'] if f['ok'])))
    return out


ROLES = {'Jiangsu HengRui Medicine': 'Exhibiting', 'Teva': 'Speaking', 'Viatris': 'Exhibiting', 'LG Chem': 'Attending',
         'Adagene': 'Exhibiting', 'Avenzo Therapeutics, Inc.': 'Speaking', 'Zai Lab': 'Attending', 'Diagonal Therapeutics': 'Attending'}


def _meeting(c, conf):
    """One company at one conference: the card in step 2 and everything the Copilot meeting brief is made of in step 3."""
    short = c['short']
    steps = ['Reading the latest signals on %s' % short, 'Checking what %s is doing at %s' % (short, conf['name']), 'Scoring fit against %s\u2019s criteria' % CUSTOMER]
    if c['contacts']:
        steps.append('Choosing who to meet')
    steps.append('Drafting your meeting brief')
    who = c['contacts'][0] if c['contacts'] else None
    questions = ['Which biologics programs will need new cell lines or more expression capacity in the next 12 to 18 months?',
                 'How are you handling cell-line development today: in house, with a CDMO, or both?',
                 'What would make a change of cell-line partner worth it for your team?']
    to_do = ['Book the meeting%s before the event fills up' % (' with %s' % who['name'] if who else ''),
             'Bring the %s one-page overview and a cell-line case study' % CUSTOMER,
             'Read the three signals above so you can open with something current',
             'Decide who from %s will attend, and what a good outcome looks like' % CUSTOMER]
    goal = 'Use %s to open a conversation about cell-line development with %s, and leave with a named technical contact and a next step.' % (conf['name'], short)
    return dict(c, role=ROLES.get(c['name'], 'Attending'), steps=steps, questions=questions, to_do=to_do, goal=goal, met=sum(1 for f in c['fit'] if f['ok']))


def _conferences(signal_companies):
    """Segment 4: the calendar (step 1), the companies at each conference (step 2) and a meeting brief for each (step 3)."""
    cphi = []
    for c in CPHI_COMPANIES:
        c = dict(c, bullets=c['points'])
        cphi.append(c)
    bio = [dict(c, contacts=c['contacts'][:3]) for c in signal_companies]
    sets = {'cphi-milan': cphi, 'bio-san-diego': bio}
    confs = []
    for conf in CONFERENCES:
        confs.append(dict(conf, companies=[_meeting(c, conf) for c in sets[conf['id']]]))
    return {'customer': CUSTOMER, 'year': YEAR, 'conferences': confs}


def _rfp():
    """Segment 6: the opportunity, requirements, bid memo, routed questions and post-submission tracking, with the counts the screens show."""
    counts = {}
    for r in RFP_REQS:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    statuses = [{'name': n, 'slug': n.lower().replace(' ', '-'), 'n': counts[n]} for n in ('Confirmed', 'Review', 'Pending', 'Question drafted', 'Decision needed') if n in counts]
    initials = lambda n: ''.join(w[0] for w in n.split()[:2])
    routes = [dict(r, n=i, initials=initials(r['to']), slug=r['kind'].lower().replace(' ', '-')) for i, r in enumerate(RFP_ROUTES)]
    people = {}
    for r in routes:
        if r['internal']:
            people.setdefault(r['to'], {'name': r['to'], 'role': r['role'], 'initials': r['initials'], 'n': 0})['n'] += 1
    return {'opp': RFP_OPP, 'reqs': [dict(r, slug=r['status'].lower().replace(' ', '-')) for r in RFP_REQS], 'statuses': statuses, 'total': len(RFP_REQS), 'memo': RFP_MEMO,
            'routes': routes, 'people': sorted(people.values(), key=lambda p: -p['n']), 'post': dict(RFP_POST, clar=[dict(c, initials=initials(c['owner'])) for c in RFP_POST['clar']]),
            'customer': CUSTOMER}


def _insights():
    """Segment 7: the market table and chart, and the team views, with bar sizes as percentages."""
    top = max(sum((c['p1'], c['p2'], c['p3'])) for c in ins.CHART)
    chart = [dict(c, total=c['p1'] + c['p2'] + c['p3'], h=round(78 * (c['p1'] + c['p2'] + c['p3']) / top, 1),
                  p1h=round(100 * c['p1'] / (c['p1'] + c['p2'] + c['p3']), 1), p2h=round(100 * c['p2'] / (c['p1'] + c['p2'] + c['p3']), 1), p3h=round(100 * c['p3'] / (c['p1'] + c['p2'] + c['p3']), 1)) for c in ins.CHART]
    L = ins.LEADS
    team = [dict(t, w=round(100 * t['assigned'] / 81, 1), aw=round(100 * t['actioned'] / 81, 1), initials=''.join(x[0] for x in t['name'].split())) for t in ins.TEAM]
    rtop = max(r['n'] for r in ins.REGIONS)
    regions = [dict(r, w=round(100 * r['n'] / rtop, 1)) for r in ins.REGIONS]
    mtop = max(m['high'] + m['medium'] + m['low'] for m in ins.MONTHS)
    months = [dict(m, total=m['high'] + m['medium'] + m['low'], h=round(78 * (m['high'] + m['medium'] + m['low']) / mtop, 1),
                   hh=round(100 * m['high'] / (m['high'] + m['medium'] + m['low']), 1), mh=round(100 * m['medium'] / (m['high'] + m['medium'] + m['low']), 1), lh=round(100 * m['low'] / (m['high'] + m['medium'] + m['low']), 1)) for m in ins.MONTHS]
    return {'market_q': ins.MARKET_Q, 'market_steps': ins.MARKET_STEPS, 'market_answer': ins.MARKET_ANSWER, 'trials': ins.TRIALS, 'chart': chart,
            'team_q': ins.TEAM_Q, 'team_steps': ins.TEAM_STEPS, 'team_answer': ins.TEAM_ANSWER, 'leads': dict(L, hw=round(100 * L['high'] / L['total'], 1), mw=round(100 * L['medium'] / L['total'], 1), lw=round(100 * L['low'] / L['total'], 1),
            pct=round(100 * L['actioned'] / L['total'])), 'team': team, 'regions': regions, 'months': months,
            'mates': [{'name': n, 'initials': ''.join(x[0] for x in n.split())} for n in ins.TEAMMATES],
            'js': {'market': {'q': ins.MARKET_Q, 'steps': ins.MARKET_STEPS, 'answer': ins.MARKET_ANSWER}, 'team': {'q': ins.TEAM_Q, 'steps': ins.TEAM_STEPS, 'answer': ins.TEAM_ANSWER}}}


def _digest(dms, signal_companies):
    """Segment 2, step 3: the four emails, built from the same companies, signals and contacts as the steps before."""
    by_name = {d['name']: d for d in dms}
    sc = {c['name']: c for c in signal_companies}
    attention = [{'name': c['short'], 'headline': h} for c, h in (
        (sc['Avenzo Therapeutics, Inc.'], 'Reverse merger closes with $215M financing'),
        (sc['Adagene'], 'Sanofi\u2019s second $8M closing completes its $25M investment'),
        (sc['Zai Lab'], 'Five medicines added to China\u2019s 2026 reimbursement list'))]
    connect = [{'n': i, 'who': by_name[n]['people'][0]['name'], 'company': by_name[n]['name'], 'title': by_name[n]['people'][0]['title']}
               for i, n in enumerate(('Avenzo Therapeutics, Inc.', 'Zai Lab', 'Diagonal Therapeutics'), 1)]
    fit_of = {c['name']: c for c in COMPANIES}
    pipeline = []
    for n in NEW_PIPELINE:
        fit = [f['why'] for f in fit_of[n['name']]['fit'] if f['ok']][:3]
        pipeline.append({'name': n['name'], 'blurb': ' '.join(re.sub(r'\s+', ' ', w) for w in fit), 'updates': [{'title': t, 'date': d} for t, d in n['updates']]})
    deep = by_name['Avenzo Therapeutics, Inc.']
    return {
        'monday': {'count': 4, 'attention': attention, 'more': 1, 'connect': connect, 'signals': sum(len(c['signals']) for c in signal_companies)},
        'pipeline': pipeline,
        'deep': {'name': 'Avenzo Therapeutics', 'blurb': 'Clinical-stage oncology company developing next-generation antibody-drug conjugates and targeted small molecules.',
                 'hq': 'San Diego, California', 'funding': 'Public, through a reverse merger with Rallybio that closed on Nov 20, 2026', 'headcount': '45\u201360',
                 'why': 'Avenzo\u2019s EGFR/HER3 bispecific ADC, AVZO-1418, reported a 63% response rate in EGFR-mutant lung cancer and is moving into a rapid global development plan. '
                        '$215M of new financing and about $267M of pro forma cash fund it, so manufacturing decisions are close. That makes Avenzo a high-priority account for Excellgene.',
                 'people': [{'name': p['name'], 'title': p['title'], 'initials': p['initials']} for p in deep['people'][:3]]},
        'newsletter': NEWSLETTER,
    }


def _companies():
    return [_decorate(c) for c in COMPANIES]


def _prompts():
    return [{'text': p['text'], 'companies': [_search_fit(_decorate(c), i + j) for j, c in enumerate(p['companies'])]} for i, p in enumerate(PROMPTS)]


@login_required
def demo_home(request):
    return redirect('pipeline:demo_classic_segment', slug=SEGMENTS[0]['slug'])


def _segment_context(segment):
    """Everything a segment's step screens need. The demo and the guide show the same screens, so both build the context here."""
    slug = segment['slug']
    steps = []
    ctas = segment.get('ctas', [])
    for n, text in enumerate(segment['steps'], 1):
        path = 'pipeline/demo/%s/%d.html' % (slug, n)  # the screen for this step, once it has been built
        try:
            template = get_template(path).template.name
        except TemplateDoesNotExist:
            template = None
        steps.append({'n': n, 'text': text, 'template': template, 'cta': ctas[n - 1] if n <= len(ctas) else None})
    companies = _companies()
    companies_ft = sorted(companies, key=lambda c: not c['name'].lower().startswith('crescent'))  # step 3 opens on crescent, which has ten criteria
    dms = _decision_makers()
    dm4 = _contacts_view(dms)
    signal_companies = _signal_companies(dms)
    digest = _digest(dms, signal_companies)
    return {
        'nav': 'demo', 'segments': SEGMENTS, 'segment': segment, 'steps': steps, 'companies': companies, 'companies_ft': companies_ft, 'dm4': dm4, 'prompts': _prompts(), 'decision_makers': dms, 'outreach_json': {'customer': CUSTOMER, 'companies': [{'name': c['name'], 'short': _short(c['name']), 'people': c['people']} for c in dms]}, 'customer': CUSTOMER, 'biolens_url': BIOLENS_URL, 'signal_companies': signal_companies, 'digest': digest, 'molecules': [dict(m, initial=m['name'][:1].upper(), rows=[dict(zip(('label', 'value', 'note', 'sources'), r)) for r in m['profile']]) for m in MOLECULES], 'rfp': _rfp(), 'ins': _insights(), 'crm_new': NEW_ACCOUNTS, 'crm_logos': CRM_LOGOS, 'crm': {'customer': CUSTOMER, 'stages': CRM_STAGES, 'existing': CRM_EXISTING, 'new': NEW_ACCOUNTS, 'contacts': CRM_CONTACTS}, 'calendar': [{'month': m, 'items': i} for m, i in CALENDAR], 'cal_year': YEAR, 'conf': _conferences(signal_companies), 'brief_json': {'customer': CUSTOMER, 'companies': signal_companies},
        'geographies': sorted({c['geography'] for c in companies}),
        'modalities': sorted({m for c in companies for m in c['modalities']}),
    }


@login_required
def demo_segment(request, slug):
    segment = BY_SLUG.get(slug)
    if segment is None:
        raise Http404('No such demo segment')
    return render(request, 'pipeline/demo.html', _segment_context(segment))


@login_required
def guide_home(request):
    cards = [dict(s, n=i, guide=GUIDE[s['slug']]) for i, s in enumerate(SEGMENTS, 1)]
    return _neutral(request, 'pipeline/guide_home.html', {'nav': 'guide', 'segments': SEGMENTS, 'segment': None, 'intro': GUIDE_INTRO, 'cards': cards, 'customer': CUSTOMER, 'biolens_url': BIOLENS_URL})


def _neutral(request, template, ctx):
    """The guide is shareable with anyone, so the customer's name never appears in it."""
    html = get_template(template).render(ctx, request)
    html = re.sub(r'excell\s?gene\.com', 'acmecdmo.com', html, flags=re.I)
    html = re.sub(r'excell\s?gene', 'Acme CDMO', html, flags=re.I)
    return HttpResponse(html)


@login_required
def guide_segment(request, slug):
    segment = BY_SLUG.get(slug)
    if segment is None:
        raise Http404('No such guide page')
    ctx = _segment_context(segment)
    g = GUIDE[slug]
    for step, gs in zip(ctx['steps'], g['steps']):
        step.update(gs)
    i = SEGMENTS.index(segment)
    ctx.update(guide=g, hints=[s.get('marks', []) for s in g['steps']], n=i + 1, total=len(SEGMENTS), prev=SEGMENTS[i - 1] if i else None, next=SEGMENTS[i + 1] if i + 1 < len(SEGMENTS) else None, intro=GUIDE_INTRO)
    return _neutral(request, 'pipeline/guide_segment.html', ctx)
