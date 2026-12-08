"""The Stevanato team setup questionnaire: one entry per question, each stored in its own column of TeamSetupResponse.

Option keys are what the database holds, so keep them stable; labels can be reworded freely.
"""
CHECK, RADIO, TEXT, PEOPLE = 'checkbox', 'radio', 'paragraph', 'people'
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

# Standard time to answer, used for the "time left" estimate: reading and deciding, plus a little per option.
BASE_SECONDS = {CHECK: 15, RADIO: 15, TEXT: 180, PEOPLE: 120}
OPTION_SECONDS = {CHECK: 3, RADIO: 3, TEXT: 0, PEOPLE: 0}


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
    keys = [o['key'] for o in q['options']]
    if q['kind'] == CHECK:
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
