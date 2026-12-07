"""The Stevanato team setup questionnaire: one entry per question, each stored in its own column of TeamSetupResponse.

Option keys are what the database holds, so keep them stable; labels can be reworded freely.
"""
CHECK, RADIO, TEXT = 'checkbox', 'radio', 'paragraph'
OTHER = 'other'
MAX_TEXT, MAX_OTHER = 5000, 500
MAX_ANSWER = 1000  # the short free-text answers on the first tab

# The company each portal is for: shown above the form, and used in questions titled with "{company}".
PORTALS = {
    'stevanato': {'name': 'Stevanato', 'logo': 'img/portals/stevanato.jpg'},
}

# Standard time to answer, used for the "time left" estimate: reading and deciding, plus a little per option.
BASE_SECONDS = {CHECK: 15, RADIO: 15, TEXT: 180}
OPTION_SECONDS = {CHECK: 3, RADIO: 3, TEXT: 0}


def _q(number, field, kind, title, options=(), other_label='Other', **extra):
    opts = [{'key': k, 'label': label, 'detail': detail, 'group': group[0] if group else ''} for k, label, detail, *group in options]
    if kind != TEXT:
        opts.append({'key': OTHER, 'label': other_label, 'detail': '', 'group': ''})
    seconds = extra.pop('seconds', BASE_SECONDS[kind] + OPTION_SECONDS[kind] * len(opts))
    extra.setdefault('max', MAX_TEXT)  # longest answer kept, for free-text questions
    return dict(number=number, field=field, kind=kind, title=title, options=opts, seconds=seconds, **extra)


def _plain(*pairs):
    return [(k, label, '') for k, label in pairs]


SECTIONS = [
    {'key': 'business', 'tab': 'Understanding your Business', 'title': 'Understanding your business', 'questions': [
        _q(1, 'business_overview', TEXT, 'What does {company} do?', help='Up to %d characters.' % MAX_ANSWER, max=MAX_ANSWER, seconds=120),
        _q(2, 'services_revenue', TEXT, 'What are the services you provide and your revenue model?', help='Up to %d characters.' % MAX_ANSWER, max=MAX_ANSWER, seconds=120),
        _q(3, 'differentiators', TEXT, 'What sets you apart from your competitors?', help='Up to %d characters.' % MAX_ANSWER, max=MAX_ANSWER, seconds=120),
    ]},
    {'key': 'targeting', 'tab': 'What kind of companies fit you?', 'title': 'What kind of companies fit you?', 'questions': [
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
    {'key': 'scoring', 'tab': 'Scoring', 'title': 'Company scoring and qualification', 'questions': [
        _q(9, 'fit_factors', CHECK, 'What factors do you consider when evaluating whether a company is a good fit for Stevanato?', _plain(
            ('modality', 'Modality'), ('therapeutic_area', 'Therapeutic Area'), ('development_stage', 'Development Stage'),
            ('packaging_requirements', 'Product / Packaging Requirements'), ('manufacturing_scale', 'Manufacturing Scale'),
            ('manufacturing_strategy', 'Manufacturing Strategy'), ('geographic_presence', 'Geographic Presence'),
            ('commercial_potential', 'Commercial Potential'), ('facility_expansion', 'Facility Expansion / Scale-up Plans'),
            ('division_fit', 'Division Fit'))),
        _q(10, 'high_fit', CHECK, 'What characteristics would make a company a HIGH-fit opportunity for Stevanato?', _plain(
            ('injectable_programs', 'Has injectable biologics, vaccines or high-value therapeutic programs.'),
            ('glass_containment', 'Requires glass vials, pre-filled syringes, cartridges or ampoules.'),
            ('rtu_containment', 'Requires Ready-to-Use (RTU) containment systems.'),
            ('advanced_delivery', 'Requires advanced drug delivery systems.'),
            ('clinical_phase', 'Has programs in Phase I, II or III.'),
            ('near_term_selection', 'Has upcoming packaging selection or commercial launch within 12–24 months.'),
            ('scale_up', 'Has significant manufacturing or scale-up requirements.'),
            ('premium_quality', 'Has premium containment and quality requirements.'),
            ('large_volume', 'Has strong commercial potential or large-volume requirements.'))),
        _q(11, 'medium_fit', CHECK, 'What characteristics would make a company a MEDIUM-fit opportunity?', _plain(
            ('few_programs', "Has 1–2 injectable programs aligned with Stevanato's capabilities."),
            ('no_immediate_need', 'Has relevant programs but no immediate packaging requirements.'),
            ('early_programs', 'Has early clinical or late preclinical programs.'),
            ('standard_glass', 'Has standard glass containment requirements.'),
            ('future_demand', 'Has potential future demand for RTU systems or advanced delivery solutions.'),
            ('limited_scale', 'Has relevant programs but limited manufacturing scale.'),
            ('limited_potential', 'Has relevant therapeutic areas but limited commercial potential.'))),
        _q(12, 'low_fit', CHECK, 'What characteristics would make a company a LOW-fit or NOT-A-FIT opportunity?', _plain(
            ('non_injectable', 'Primarily develops oral solids, topicals or non-injectable products.'),
            ('materials_outside', "Requires packaging materials outside Stevanato's capabilities."),
            ('delivery_not_offered', 'Requires delivery systems not offered by Stevanato.'),
            ('discovery_only', 'Only has discovery-stage programs with no lead candidates.'),
            ('exclusive_suppliers', 'Already has established exclusive packaging suppliers.'),
            ('in_house', 'Has in-house manufacturing capabilities that reduce external requirements.'),
            ('low_volume', 'Has very low manufacturing volumes.'),
            ('commodity_generics', 'Focuses primarily on commodity generics with high price sensitivity.'),
            ('outside_geography', "Operates in geographies outside Stevanato's target markets."))),
        _q(13, 'fit_method', RADIO, "How should a company's overall fit be determined?", _plain(
            ('most_advanced', 'Based on its most advanced clinical program.'),
            ('majority_pipeline', 'Based on the majority of its pipeline programs.'),
            ('strongest_opportunity', 'Based on its strongest individual opportunity.'),
            ('combined', 'Based on a combination of pipeline alignment, technical fit and commercial potential.'))),
    ]},
    {'key': 'contacts', 'tab': 'Contacts', 'title': 'Decision-makers and target contacts', 'questions': [
        _q(14, 'stakeholders', CHECK, 'Which types of decision-makers or stakeholders does your team typically reach out to?', [
            ('cmc_manufacturing', 'CMC & Manufacturing', 'Head of CMC, Director of Manufacturing, Head of Technical Operations, Head of Process Development.'),
            ('procurement', 'Procurement & Supply Chain', 'Director of Procurement, Sourcing Manager, Head of Supply Chain, VP Procurement.'),
            ('engineering', 'Engineering & Capital Projects', 'Head of Engineering, Director of Capital Projects, VP Engineering, Plant Head.'),
            ('rnd', 'R&D & Formulation', 'CSO, Head of R&D, Director of Formulation, VP R&D, Head of Drug Product Development.'),
            ('executive', 'Executive Leadership', 'CEO, COO, CBO, President, Managing Director.'),
        ], other_label='Other (please specify)'),
        _q(15, 'priority_stakeholders', CHECK, 'Which stakeholders should be prioritized when identifying contacts at a target company?', _plain(
            ('technical', 'Technical / Manufacturing Decision-Makers'), ('procurement', 'Procurement & Supply Chain'),
            ('engineering', 'Engineering & Capital Projects'), ('rnd', 'R&D & Formulation'), ('executive', 'Executive Leadership'))),
    ]},
    {'key': 'additional', 'tab': 'Additional', 'title': 'Additional inputs', 'questions': [
        _q(16, 'additional_inputs', TEXT, 'Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?',
           help='If there is nothing to add, write "None".'),
    ]},
]

QUESTIONS = {q['field']: q for s in SECTIONS for q in s['questions']}


def other_field(field):
    return field + '_other'


def clean_value(name, value):
    """The value to store for one input, or ValueError. `name` is a question field, its "_other" text or a group's "Other" text."""
    if name.endswith('_other') and name[:-6] in QUESTIONS and QUESTIONS[name[:-6]]['kind'] != TEXT:
        if not isinstance(value, str):
            raise ValueError(name)
        return value[:MAX_OTHER]
    q = QUESTIONS.get(name)
    if not q:
        raise ValueError(name)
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
