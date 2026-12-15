"""The Stevanato team setup questionnaire: one entry per question, each stored in its own column of TeamSetupResponse.

Option keys are what the database holds, so keep them stable; labels can be reworded freely.
"""
CHECK, RADIO, TEXT, PEOPLE = 'checkbox', 'radio', 'paragraph', 'people'
TOGGLES, PARAMS = 'toggles', 'params'  # a list of switches; a list of {name, text} boxes
MAX_PARAMS, MAX_PARAM_NAME = 20, 100
OTHER = 'other'
MAX_TEXT, MAX_OTHER = 5000, 500
PERSON_KEYS = ('name', 'email', 'territory')
MAX_PEOPLE, MAX_PERSON_TEXT = 100, 200
MAX_ANSWER = 1000  # the short free-text answers on the business and scoring tabs

# The company each portal is for: shown above the form, and used in questions titled with "{company}".
PORTALS = {
    'stevanato': {'name': 'Stevanato', 'logo': 'img/portals/stevanato.jpg', 'email_domain': 'stevanatogroup.com',
                  'example_names': ('Simone', 'Fabio')},
    'mabion': {'name': 'Mabion', 'logo': 'img/portals/mabion.jpg', 'email_domain': 'mabion.eu', 'example_names': ('Anna', 'Piotr'),
               'examples': {  # the made-up examples beside the form, reworded for a biologics CDMO
                   'need': 'Phase III antibody needs a manufacturing partner', 'decision': 'CDMO selection expected within 12 months',
                   'oral': 'No biologics programs', 'site': 'New programs may need outside capacity.', 'trial': 'Trial · monoclonal antibody',
                   'device': 'Commercial supply planning usually follows.', 'rival': 'Cobalt Biomanufacturing',
                   'capacity': 'Planning commercial supply for 2028', 'sitehead': 'Helix Vaccines announces a new vaccine program',
                   'facility': 'Pipeline · vaccines'},
               # Example answers shown in empty boxes, where the default ones are about Stevanato's business.
               'placeholders': {
                   'high_opportunity': 'e.g. Biologics in preclinical to Phase III that needs a CDMO for development, analytics or GMP manufacturing within 12 to 24 months.',
                   'medium_opportunity': 'e.g. Relevant modality but earlier stage, or the outsourcing decision is more than two years away.',
                   'low_opportunity': 'e.g. No biologics in the pipeline, no funding, or already committed to another manufacturer.',
                   'watchlist': 'e.g. monoclonal antibody, tech transfer, Company A, Company B'}},
}

# For companies with no wording of their own above: nothing specific to one customer's business.
NEUTRAL = {
    'example_names': ('Anna', 'Alex'),
    'placeholders': {
        'high_opportunity': 'e.g. A program that needs what you offer, with a partner decision within 12 to 24 months.',
        'medium_opportunity': 'e.g. Relevant science but earlier stage, or the decision is more than two years away.',
        'low_opportunity': 'e.g. Nothing in the pipeline that needs you, no funding, or already committed elsewhere.',
        'watchlist': 'e.g. a technology, a disease area, Company A, Company B',
    },
    'examples': {
        'need': 'Phase III program needs an outside partner', 'decision': 'Partner decision expected within 12 months',
        'oral': 'No relevant programs', 'site': 'New programs may need outside partners.', 'trial': 'Trial · new study',
        'device': 'Partner selection usually follows.', 'rival': 'Cobalt Partners', 'capacity': 'Planning commercial supply for 2028',
        'sitehead': 'Helix Vaccines announces a new program', 'facility': 'Pipeline · vaccines',
    },
}


def company_for(team):
    """What the form shows about a team: the database row, plus any wording written for it above."""
    return dict(PORTALS.get(team.slug, NEUTRAL), slug=team.slug, name=team.name, email_domain=team.email_domain, logo_url=team.logo_url)


# Standard time to answer, used for the "time left" estimate: reading and deciding, plus a little per option.
BASE_SECONDS = {CHECK: 15, RADIO: 15, TEXT: 180, PEOPLE: 120, TOGGLES: 60, PARAMS: 240}
OPTION_SECONDS = {CHECK: 3, RADIO: 3, TEXT: 0, PEOPLE: 0, TOGGLES: 3, PARAMS: 0}


def _q(number, field, kind, title, options=(), other_label='Other', **extra):
    opts = [{'key': k, 'label': label, 'detail': detail, 'group': group[0] if group else ''} for k, label, detail, *group in options]
    if kind in (CHECK, RADIO):
        opts.append({'key': OTHER, 'label': other_label, 'detail': '', 'group': ''})
    seconds = extra.pop('seconds', BASE_SECONDS[kind] + OPTION_SECONDS[kind] * len(opts))
    extra.setdefault('max', MAX_TEXT)  # longest answer kept, for free-text questions
    return dict(number=number, field=field, kind=kind, title=title, options=opts, seconds=seconds, **extra)


def _plain(*pairs):
    return [(k, label, '') for k, label in pairs]


SECTIONS = [
    {'key': 'business', 'nav': 'Your business', 'tab': 'Understanding your Business', 'title': 'Understanding your business', 'questions': [
        _q(1, 'business_overview', TEXT, 'What does {company} do?', max=MAX_ANSWER, seconds=120),
        _q(2, 'services_revenue', TEXT, 'What are the services you provide and your revenue model?', max=MAX_ANSWER, seconds=120),
        _q(3, 'differentiators', TEXT, 'What sets you apart from your competitors?', max=MAX_ANSWER, seconds=120),
    ]},
    {'key': 'targeting', 'nav': 'Company fit', 'tab': 'What kind of companies fit you?', 'title': 'What kind of companies fit you?', 'questions': [
        _q(4, 'org_types', CHECK, 'What kind of organisations do you sell to?', _plain(
            ('large_pharma', 'Large pharma'), ('midsize_pharma', 'Mid-size pharma'), ('specialty_pharma', 'Specialty pharma'),
            ('generic_pharma', 'Generic pharma'), ('funded_biotech', 'Funded biotech'), ('emerging_biotech', 'Emerging / virtual biotech'),
            ('biosimilar_developer', 'Biosimilar developer'), ('vaccine_manufacturer', 'Vaccine manufacturer'), ('cdmo_cmo', 'CDMO / CMO'),
            ('cro', 'CRO'), ('diagnostics', 'Diagnostics company'), ('device_combination', 'Medical device / combination product company'),
            ('academic', 'Academic / research institute'), ('government', 'Government / public health body')),
           other_label='Other (please specify)'),
        _q(5, 'clinical_stages', CHECK, 'Which clinical stages do you target?', _plain(
            ('discovery', 'Discovery'), ('preclinical', 'Preclinical'), ('phase_i', 'Phase I'), ('phase_ii', 'Phase II'), ('phase_iii', 'Phase III'),
            ('regulatory_submission', 'Regulatory submission'), ('commercialized', 'Commercialized'), ('lifecycle_management', 'Lifecycle management')),
           other_label='Other (please specify)'),
        _q(6, 'modalities', CHECK, 'Which modalities do you work with?', _plain(
            ('adc', 'Antibody-Drug Conjugate (ADC)'), ('biologics', 'Biologics'), ('biosimilar', 'Biosimilar'), ('bispecific_antibody', 'Bispecific Antibody'),
            ('cell_therapy', 'Cell Therapy'), ('digital_therapeutics', 'Digital Therapeutics'), ('gene_editing', 'Gene Editing'), ('gene_therapy', 'Gene Therapy'),
            ('glp1_peptides', 'GLP-1 / Peptides'), ('medical_device', 'Medical Device'), ('microbiome', 'Microbiome'), ('monoclonal_antibody', 'Monoclonal Antibody (mAb)'),
            ('radiopharmaceutical', 'Radiopharmaceutical'), ('recombinant_protein', 'Recombinant Protein'), ('rna_therapeutics', 'RNA Therapeutics'),
            ('small_molecule', 'Small Molecule'), ('vaccines', 'Vaccines')),
           other_label='Other (please specify)'),
        _q(7, 'therapeutic_areas', CHECK, 'Which therapeutic areas do you focus on?', _plain(
            ('oncology', 'Oncology'), ('immunology', 'Immunology'), ('neurology', 'Neurology'), ('cardiovascular', 'Cardiovascular'),
            ('metabolic_disorders', 'Metabolic Disorders'), ('infectious_diseases', 'Infectious Diseases'), ('rare_diseases', 'Rare Diseases'),
            ('respiratory', 'Respiratory'), ('ophthalmology', 'Ophthalmology'), ('hematology', 'Hematology'), ('dermatology', 'Dermatology'),
            ('womens_health', "Women's Health")),
           other_label='Other (please specify)'),
        _q(8, 'funding_stages', CHECK, 'Which funding stages can pay for your services?', _plain(
            ('seed', 'Seed'), ('series_a', 'Series A'), ('series_b', 'Series B'), ('series_c_later', 'Series C and later'),
            ('publicly_listed', 'Publicly listed'), ('private_profitable', 'Private and profitable'), ('grant_funded', 'Grant or government funded')),
           other_label='Other (please specify)'),
    ]},
    {'key': 'scoring', 'nav': 'Scoring', 'tab': 'Scoring', 'title': 'How should BioLens score opportunities for you?',
     'intro': 'For companies that pass Company fit, tell us in your own words what makes an account worth your time. We turn these into High, Medium and Low on every account.',
     'questions': [
        _q(9, 'high_opportunity', TEXT, 'What characteristics would make a company a HIGH-fit opportunity for {company}?',
           help='The accounts your reps should act on now.', max=MAX_ANSWER, seconds=120,
           placeholder='e.g. Injectable biologics or vaccines in Phase I to III, needs vials, PFS or cartridges, and has a packaging decision or launch within 12 to 24 months.'),
        _q(10, 'medium_opportunity', TEXT, 'What characteristics would make a company a MEDIUM-fit opportunity for {company}?',
           help='Worth watching or nurturing.', max=MAX_ANSWER, seconds=120,
           placeholder='e.g. Relevant modality but earlier stage, or the packaging decision is more than two years away.'),
        _q(11, 'low_opportunity', TEXT, 'What characteristics would make a company a LOW-fit opportunity for {company}?',
           help='Not worth time right now.', max=MAX_ANSWER, seconds=120,
           placeholder='e.g. Pipeline outside injectables, no funding, or already committed to another supplier.'),
    ]},
    {'key': 'team', 'nav': 'Teams and regions', 'tab': 'Your Teams and Regions', 'title': 'Team, regions and territories',
     'intro': 'Where your team sells and who covers what. We use this to split accounts between reps and to filter their digests.',
     'questions': [
        _q(12, 'geographies', CHECK, 'Which geographies do you target?', _plain(
            ('north_america', 'North America'), ('europe', 'Europe'), ('asia_pacific', 'Asia-Pacific'),
            ('latin_america', 'Latin America'), ('middle_east_africa', 'Middle East & Africa')),
           other_label='Other (please specify)'),
        _q(13, 'territories', TEXT, 'Within those, do you target any specific countries, states or regions?',
           help='Leave blank if you cover the whole geography.', max=MAX_ANSWER, seconds=60, optional=True,
           placeholder='e.g. North America: Massachusetts, New Jersey, California. Europe: Germany, Switzerland, Italy.'),
        _q(14, 'bd_team', PEOPLE, 'Which BD person handles which territory?', help='One row per person. Add as many as you need.'),
    ]},
    {'key': 'research', 'nav': 'Account research', 'tab': 'Account research', 'title': 'Account research',
     'intro': 'What we research inside each account: the people to contact and the drug programs that matter to you.',
     'questions': [
        _q(15, 'stakeholders', CHECK, 'Which decision makers does your team typically reach out to?', [
            ('cmc_manufacturing', 'CMC & Manufacturing', 'Head of CMC, Director of Manufacturing, Head of Technical Operations, Head of Process Development.'),
            ('procurement', 'Procurement & Supply Chain', 'Director of Procurement, Sourcing Manager, Head of Supply Chain, VP Procurement.'),
            ('engineering', 'Engineering & Capital Projects', 'Head of Engineering, Director of Capital Projects, VP Engineering, Plant Head.'),
            ('rnd', 'R&D & Formulation', 'CSO, Head of R&D, Director of Formulation, VP R&D, Head of Drug Product Development.'),
            ('device_combination', 'Device & Combination Products', 'Head of Device Development, Human Factors Lead, Combination Product Director.'),
            ('quality_regulatory', 'Quality & Regulatory', 'Head of Quality, QA Director, Regulatory Affairs Director.'),
            ('executive', 'Executive Leadership', 'CEO, COO, CBO, President, Managing Director.'),
        ], other_label='Other (please specify)'),
        _q(16, 'drug_programs', CHECK, 'What kind of drug programs should we track?', _plain(
            ('injectable_biologics', 'Injectable biologics'), ('vaccines', 'Vaccines'), ('glp1_peptides', 'GLP-1 and other peptides'),
            ('cell_gene', 'Cell and gene therapies'), ('biosimilars', 'Biosimilars'), ('self_administered', 'Self-administered injectables'),
            ('high_volume', 'High-volume commercial injectables'), ('ophthalmic', 'Ophthalmic injectables')),
           other_label='Other (please specify)'),
    ]},
    {'key': 'watchlist', 'nav': 'Watchlist', 'tab': 'Watchlist', 'title': 'Watchlist', 'questions': [
        _q(17, 'watchlist', TEXT, 'Are there any keywords, accounts or organizations you would like to keep track of through our watchlist emails?',
           help='Optional. A list separated by commas works best.', optional=True,
           placeholder='e.g. pre-filled syringes, fill-finish expansion, Company A, Company B'),
    ]},
    {'key': 'additional', 'nav': 'Additional', 'tab': 'Additional', 'title': 'Additional inputs', 'questions': [
        _q(18, 'additional_inputs', TEXT, 'Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?',
           help='Optional. Leave blank if there is nothing to add.', optional=True),
    ]},
]

# The parameters a priority level is described by: (name, example for High, Medium, Low). Teams can remove them or add their own.
PARAMETERS = [
    ('Technical fit', 'Chemistry we run routinely, with a scalable route.', 'In scope, but with hard steps that need a closer look.', 'Out-of-scope modality, or steps we cannot run.'),
    ('Volume potential', 'Large expected commercial demand, in kg per year.', 'Moderate expected demand.', 'Small expected demand.'),
    ('Stage and timing', 'Late stage, or a readout within 12 months.', 'Early clinical.', 'Preclinical, or no clear timeline.'),
    ('Outsourcing openness', 'No in-house manufacturing, or a single-source supplier.', 'Already has a partner, with no sign of switching.', 'Makes it in-house, or is locked into a long contract.'),
    ('Sponsor viability', 'Recently funded, listed, or partnered with big pharma.', 'Funded, but with a short cash runway.', 'Short of cash, or the program is on hold.'),
]


def _levels(number, field, level, column, **extra):
    defaults = [{'name': p[0], 'text': '', 'example': 'e.g. ' + p[column]} for p in PARAMETERS]
    return _q(number, field, PARAMS, 'What makes a molecule a %s priority for {company}?' % level, defaults=defaults, max=MAX_ANSWER, **extra)


SECTIONS += [
    {'key': 'rdcapabilities', 'track': 'rd', 'nav': 'R&D capabilities', 'tab': 'R&D capabilities', 'title': 'What your R&D teams can make',
     'intro': 'We read these before assessing any molecule.', 'questions': [
        _q(19, 'rd_platform', TEXT, 'What can you make, at what scale, and what are your limits?', max=MAX_ANSWER, seconds=150,
           help='What your chemistry and manufacturing teams can and cannot do.',
           placeholder='e.g. Modalities and routes you run, facilities and the largest scale, and what you do not take on.'),
        _q(20, 'rd_criteria', TEXT, 'Which kinds of molecules do you want us to find and assess?', max=MAX_ANSWER, seconds=120,
           help='Which molecules are worth assessing in the first place.',
           placeholder='e.g. Modalities, stages and therapeutic areas of interest, and what is not of interest.'),
        _q(21, 'rd_priorities', TEXT, 'What should weigh most, and when should a molecule always score low?', max=MAX_ANSWER, seconds=120,
           help='What matters most when the factors disagree, and any hard rules.',
           placeholder='e.g. Technical fit and volume matter most, then timing. Always score Low if the modality is out of scope.'),
    ]},
    {'key': 'rdprofile', 'track': 'rd', 'nav': 'Molecule profile', 'tab': 'Molecule profile', 'title': 'What should every molecule profile show?',
     'intro': 'Switch on what you want in your R&D view. We fill these in for every molecule.', 'questions': [
        _q(22, 'rd_profile_fields', TOGGLES, 'Which of these should we capture?', [
            ('product_name', 'Product name', 'Sponsor code, generic name (INN), brand name, other names.'),
            ('product_type', 'Product type', 'Modality; innovator, generic or biosimilar.'),
            ('active_ingredient', 'Active ingredient', 'Name and salt form, molecular weight, structure or mechanism, sequence and length for peptides.'),
            ('therapeutic_area', 'Therapeutic area', 'Therapeutic area, lead indication, all indications.'),
            ('development_stage', 'Development stage', 'Current phase, trial ID, next readout date, expected Phase 3 or filing date.'),
            ('dosage_form', 'Dosage form', 'Planned form (tablet, capsule, injectable), strength and dosing frequency.'),
            ('route', 'Route of administration', 'Oral, IV or subcutaneous; for peptides, oral or long-acting injectable.'),
            ('target_population', 'Target population', 'Patient group, estimated number of patients, chronic or short-term treatment.'),
            ('regulatory_status', 'Regulatory status', 'Orphan, breakthrough or fast track designations, approvals by market, filing pathway.'),
            ('patent_status', 'Patent status', 'Core patent, patent expiry, exclusivity end date.'),
            ('market_availability', 'Market availability', 'Where it is sold today: approved markets, generic competitors, sales.'),
            ('manufacturer', 'Manufacturer', 'Current maker or supplier, country of manufacture, source (SEC filing, regulatory filing, press release).'),
            ('sponsor', 'Sponsor', 'Company name, HQ country, public or private, latest funding.'),
            ('scope_check', 'Scope check', 'Moves a molecule to a separate list before scoring: a modality you do not handle, a new formulation of an approved product, '
                                           'an inactive program, a region you do not serve, or an existing customer.'),
        ]),
        _q(23, 'rd_extra_fields', TEXT, 'Any extra fields you want?', max=MAX_ANSWER, seconds=60, optional=True,
           help='Optional. Name, what to capture, and whether it is text or a number.', placeholder='e.g. Step count (number), potency band (text).'),
    ]},
    {'key': 'rdscoring', 'track': 'rd', 'nav': 'R&D scoring', 'tab': 'R&D scoring', 'title': 'How should we score molecules?',
     'intro': 'Describe High, Medium and Low in your own words, one parameter at a time. Remove any that do not matter to you.', 'questions': [
        _levels(24, 'rd_high', 'HIGH', 1),
        _levels(25, 'rd_medium', 'MEDIUM', 2),
        _levels(26, 'rd_low', 'LOW', 3),
    ]},
    {'key': 'rdactions', 'track': 'rd', 'nav': 'R&D actions', 'tab': 'R&D actions', 'title': 'What should happen after a molecule is scored?',
     'intro': 'We write a short to-do list so your team knows what to check before a Go or No-Go.', 'questions': [
        _q(27, 'rd_action_teams', CHECK, 'Which teams should get actions?', _plain(
            ('bd_commercial', 'BD & Commercial'), ('chemistry', 'Technical / Process R&D'), ('regulatory', 'Regulatory, IP & Quality'),
            ('supply_chain', 'Supply chain'), ('finance', 'Finance')), other_label='Other (please specify)'),
        _q(28, 'rd_bd_checks', CHECK, 'What should your BDs find out before reaching out?', _plain(
            ('current_maker', 'Who makes or supplies it today, and where'), ('contacts', 'Who to contact'), ('demand', 'How much they will need, and when'),
            ('other_suppliers', 'Other suppliers already in the picture'), ('funding', "The sponsor's funding and partners"),
            ('next_trigger', 'The next trigger (readout, phase change, filing)')), other_label='Other (please specify)'),
        _q(29, 'rd_tech_checks', CHECK, 'What should your technical and regulatory teams check?', _plain(
            ('route_risks', 'Technical complexity and scale-up risks'), ('potency', 'Potency and handling needs'), ('patents', 'Patent and exclusivity dates'),
            ('filings', 'Regulatory filings and their status')), other_label='Other (please specify)'),
        _q(30, 'rd_sources', CHECK, 'Where should actions point people to look?', _plain(
            ('sec', 'SEC filings and annual reports'), ('press', 'Press releases'), ('clinicaltrials', 'ClinicalTrials.gov'), ('dmf_cep', 'Regulatory filing databases'),
            ('patent_databases', 'Patent databases'), ('trade_data', 'Trade data'), ('linkedin', 'LinkedIn')), other_label='Other (please specify)'),
        _q(31, 'rd_always_check', TEXT, "Anything your team always checks that isn't listed above?", max=MAX_ANSWER, seconds=60, optional=True,
           help='Optional.', placeholder='e.g. If the current supplier is in a region at risk, flag a possible supplier switch.'),
    ]},
]

def sections_for(team):
    """The tabs this team sees. A section belongs to the BD setup unless it says track='rd'; add R&D tabs to SECTIONS that way."""
    on = {'bd': team.bd_enabled, 'rd': team.rd_enabled}
    return [s for s in SECTIONS if on[s.get('track', 'bd')]]


def has_rd_questions():
    return any(s.get('track') == 'rd' for s in SECTIONS)


QUESTIONS = {q['field']: q for s in SECTIONS for q in s['questions']}


def region_labels():
    """The regions a person can be given to cover: the same ones the team can target."""
    return [o['label'] for o in QUESTIONS['geographies']['options'] if o['key'] != OTHER]


def other_field(field):
    return field + '_other'


def clean_value(name, value):
    """The value to store for one input, or ValueError. `name` is a question field, its "_other" text or a group's "Other" text."""
    if name.endswith('_other') and name[:-6] in QUESTIONS and QUESTIONS[name[:-6]]['kind'] in (CHECK, RADIO):
        if not isinstance(value, str):
            raise ValueError(name)
        return value[:MAX_OTHER]
    q = QUESTIONS.get(name)
    if not q:
        raise ValueError(name)
    if q['kind'] == PEOPLE:
        if not isinstance(value, list) or len(value) > MAX_PEOPLE or not all(
                isinstance(row, dict) and set(row) <= {*PERSON_KEYS, 'digest'} and isinstance(row.get('digest', False), bool)
                and all(isinstance(row.get(k, ''), str) for k in PERSON_KEYS) for row in value):
            raise ValueError(name)
        rows = [dict({k: row.get(k, '')[:MAX_PERSON_TEXT] for k in PERSON_KEYS}, digest=row.get('digest', False)) for row in value]
        return [row for row in rows if any(row[k].strip() for k in PERSON_KEYS)]  # blank rows are not kept
    if q['kind'] == PARAMS:
        if not isinstance(value, list) or len(value) > MAX_PARAMS or not all(
                isinstance(row, dict) and set(row) <= {'name', 'text'} and all(isinstance(v, str) for v in row.values()) for row in value):
            raise ValueError(name)
        rows = [{'name': row.get('name', '')[:MAX_PARAM_NAME], 'text': row.get('text', '')[:q['max']]} for row in value]
        return [row for row in rows if row['name'].strip() or row['text'].strip()]
    keys = [o['key'] for o in q['options']]
    if q['kind'] in (CHECK, TOGGLES):
        if not isinstance(value, list) or any(v not in keys for v in value):
            raise ValueError(name)
        return [k for k in keys if k in value]
    if not isinstance(value, str):
        raise ValueError(name)
    if q['kind'] == RADIO:
        if value and value not in keys:
            raise ValueError(name)
        return value
    return value[:q['max']]
