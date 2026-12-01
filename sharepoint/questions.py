"""The Stevanato team setup questionnaire: one entry per question, each stored in its own column of TeamSetupResponse.

Option keys are what the database holds, so keep them stable; labels can be reworded freely.
"""
CHECK, RADIO, TEXT = 'checkbox', 'radio', 'paragraph'
OTHER = 'other'
MAX_TEXT, MAX_OTHER = 5000, 500

# Standard time to answer, used for the "time left" estimate: reading and deciding, plus a little per option.
BASE_SECONDS = {CHECK: 15, RADIO: 15, TEXT: 180}
OPTION_SECONDS = {CHECK: 3, RADIO: 3, TEXT: 0}


def _q(number, field, kind, title, options=(), other_label='Other', **extra):
    opts = [{'key': k, 'label': label, 'detail': detail, 'group': group[0] if group else ''} for k, label, detail, *group in options]
    if kind != TEXT:
        opts.append({'key': OTHER, 'label': other_label, 'detail': '', 'group': ''})
    return dict(number=number, field=field, kind=kind, title=title, options=opts,
                seconds=BASE_SECONDS[kind] + OPTION_SECONDS[kind] * len(opts), **extra)


def _plain(*pairs):
    return [(k, label, '') for k, label in pairs]


def _grouped(*groups):
    """Options shown under a heading each, ending in that group's own "Other". Keys are "group.value", e.g. "modality.biologics"."""
    return [('%s.%s' % (group, key), label, '', heading) for group, heading, values in groups for key, label in [*values, (OTHER, 'Other')]]


SECTIONS = [
    {'key': 'scoring', 'tab': 'Scoring', 'title': 'Company scoring and qualification', 'questions': [
        _q(1, 'fit_factors', CHECK, 'What factors do you consider when evaluating whether a company is a good fit for Stevanato?', _plain(
            ('modality', 'Modality'), ('therapeutic_area', 'Therapeutic Area'), ('development_stage', 'Development Stage'),
            ('packaging_requirements', 'Product / Packaging Requirements'), ('manufacturing_scale', 'Manufacturing Scale'),
            ('manufacturing_strategy', 'Manufacturing Strategy'), ('geographic_presence', 'Geographic Presence'),
            ('commercial_potential', 'Commercial Potential'), ('facility_expansion', 'Facility Expansion / Scale-up Plans'),
            ('division_fit', 'Division Fit'))),
        _q(2, 'high_fit', CHECK, 'What characteristics would make a company a HIGH-fit opportunity for Stevanato?', _plain(
            ('injectable_programs', 'Has injectable biologics, vaccines or high-value therapeutic programs.'),
            ('glass_containment', 'Requires glass vials, pre-filled syringes, cartridges or ampoules.'),
            ('rtu_containment', 'Requires Ready-to-Use (RTU) containment systems.'),
            ('advanced_delivery', 'Requires advanced drug delivery systems.'),
            ('clinical_phase', 'Has programs in Phase I, II or III.'),
            ('near_term_selection', 'Has upcoming packaging selection or commercial launch within 12–24 months.'),
            ('scale_up', 'Has significant manufacturing or scale-up requirements.'),
            ('premium_quality', 'Has premium containment and quality requirements.'),
            ('large_volume', 'Has strong commercial potential or large-volume requirements.'))),
        _q(3, 'medium_fit', CHECK, 'What characteristics would make a company a MEDIUM-fit opportunity?', _plain(
            ('few_programs', "Has 1–2 injectable programs aligned with Stevanato's capabilities."),
            ('no_immediate_need', 'Has relevant programs but no immediate packaging requirements.'),
            ('early_programs', 'Has early clinical or late preclinical programs.'),
            ('standard_glass', 'Has standard glass containment requirements.'),
            ('future_demand', 'Has potential future demand for RTU systems or advanced delivery solutions.'),
            ('limited_scale', 'Has relevant programs but limited manufacturing scale.'),
            ('limited_potential', 'Has relevant therapeutic areas but limited commercial potential.'))),
        _q(4, 'low_fit', CHECK, 'What characteristics would make a company a LOW-fit or NOT-A-FIT opportunity?', _plain(
            ('non_injectable', 'Primarily develops oral solids, topicals or non-injectable products.'),
            ('materials_outside', "Requires packaging materials outside Stevanato's capabilities."),
            ('delivery_not_offered', 'Requires delivery systems not offered by Stevanato.'),
            ('discovery_only', 'Only has discovery-stage programs with no lead candidates.'),
            ('exclusive_suppliers', 'Already has established exclusive packaging suppliers.'),
            ('in_house', 'Has in-house manufacturing capabilities that reduce external requirements.'),
            ('low_volume', 'Has very low manufacturing volumes.'),
            ('commodity_generics', 'Focuses primarily on commodity generics with high price sensitivity.'),
            ('outside_geography', "Operates in geographies outside Stevanato's target markets."))),
        _q(5, 'fit_method', RADIO, "How should a company's overall fit be determined?", _plain(
            ('most_advanced', 'Based on its most advanced clinical program.'),
            ('majority_pipeline', 'Based on the majority of its pipeline programs.'),
            ('strongest_opportunity', 'Based on its strongest individual opportunity.'),
            ('combined', 'Based on a combination of pipeline alignment, technical fit and commercial potential.'))),
    ]},
    {'key': 'targeting', 'tab': 'Targeting', 'title': 'Company filters and targeting criteria', 'questions': [
        _q(6, 'filters', CHECK, 'Which of the following filters should we use to identify and qualify companies?', _grouped(
            ('modality', 'Modality', [('adc', 'Antibody-Drug Conjugate (ADC)'), ('biologics', 'Biologics'), ('biosimilars', 'Biosimilar'), ('bispecific_antibody', 'Bispecific Antibody'), ('cell_therapy', 'Cell Therapy'), ('digital_therapeutics', 'Digital Therapeutics'), ('gene_editing', 'Gene Editing'), ('gene_therapy', 'Gene Therapy'), ('medical_device', 'Medical Device'), ('microbiome', 'Microbiome'), ('mabs', 'Monoclonal Antibody (mAb)'), ('radiopharmaceutical', 'Radiopharmaceutical'), ('peptides', 'Recombinant Protein / Peptide'), ('rna_therapeutics', 'RNA Therapeutics'), ('small_molecules', 'Small Molecule'), ('vaccines', 'Vaccines')]),
            ('therapeutic_area', 'Therapeutic Area', [('oncology', 'Oncology'), ('immunology', 'Immunology'), ('neurology', 'Neurology'), ('cardiovascular', 'Cardiovascular'), ('metabolic_disorders', 'Metabolic Disorders'), ('infectious_diseases', 'Infectious Diseases'), ('rare_diseases', 'Rare Diseases'), ('respiratory', 'Respiratory')]),
            ('development_stage', 'Development Stage', [('preclinical', 'Preclinical'), ('phase_i', 'Phase I'), ('phase_ii', 'Phase II'), ('phase_iii', 'Phase III'), ('regulatory_submission', 'Regulatory Submission'), ('commercialized', 'Commercialized')]),
            ('product_focus', 'Service / Product Focus', [('primary_packaging', 'Primary Packaging'), ('drug_containment', 'Drug Containment'), ('drug_delivery', 'Drug Delivery'), ('inspection_systems', 'Inspection Systems'), ('assembly', 'Assembly'), ('packaging_solutions', 'Packaging Solutions'), ('contract_manufacturing', 'Contract Manufacturing')]),
            ('geography', 'Geographic Focus', [('north_america', 'North America'), ('europe', 'Europe'), ('asia_pacific', 'Asia-Pacific'), ('latin_america', 'Latin America'), ('middle_east_africa', 'Middle East & Africa')]),
            ('manufacturing_strategy', 'Manufacturing Strategy', [('in_house', 'In-house'), ('cdmo', 'CDMO'), ('outsourced', 'Outsourced'), ('hybrid', 'Hybrid')]),
            ('scale_up', 'Scale-up Requirements', [('clinical_scale', 'Clinical-scale'), ('commercial_scale', 'Commercial-scale'), ('high_volume_manufacturing', 'High-volume manufacturing'), ('new_facility_setup', 'New facility setup'), ('facility_expansion', 'Facility expansion'), ('technology_transfer', 'Technology transfer')])), other_label='Other filters (please specify)'),
        _q(7, 'divisions', CHECK, 'Which Stevanato divisions should be considered when assessing company fit?', _plain(
            ('containment', 'Drug Containment Solutions'), ('delivery', 'Drug Delivery Systems'),
            ('engineering', 'Engineering Systems'), ('contract_manufacturing', 'Contract Manufacturing'))),
    ]},
    {'key': 'contacts', 'tab': 'Contacts', 'title': 'Decision-makers and target contacts', 'questions': [
        _q(8, 'stakeholders', CHECK, 'Which types of decision-makers or stakeholders does your team typically reach out to?', [
            ('cmc_manufacturing', 'CMC & Manufacturing', 'Head of CMC, Director of Manufacturing, Head of Technical Operations, Head of Process Development.'),
            ('procurement', 'Procurement & Supply Chain', 'Director of Procurement, Sourcing Manager, Head of Supply Chain, VP Procurement.'),
            ('engineering', 'Engineering & Capital Projects', 'Head of Engineering, Director of Capital Projects, VP Engineering, Plant Head.'),
            ('rnd', 'R&D & Formulation', 'CSO, Head of R&D, Director of Formulation, VP R&D, Head of Drug Product Development.'),
            ('executive', 'Executive Leadership', 'CEO, COO, CBO, President, Managing Director.'),
        ], other_label='Other (please specify)'),
        _q(9, 'priority_stakeholders', CHECK, 'Which stakeholders should be prioritized when identifying contacts at a target company?', _plain(
            ('technical', 'Technical / Manufacturing Decision-Makers'), ('procurement', 'Procurement & Supply Chain'),
            ('engineering', 'Engineering & Capital Projects'), ('rnd', 'R&D & Formulation'), ('executive', 'Executive Leadership'))),
    ]},
    {'key': 'additional', 'tab': 'Additional', 'title': 'Additional inputs', 'questions': [
        _q(10, 'additional_inputs', TEXT, 'Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?',
           help='If there is nothing to add, write "None".'),
    ]},
]

QUESTIONS = {q['field']: q for s in SECTIONS for q in s['questions']}


def other_field(field):
    return field + '_other'


def group_other_name(key):
    """The text box for a group's "Other": option "modality.other" of filters is typed into "filters_other.modality"."""
    field, group = 'filters', key.split('.')[0]
    return '%s.%s' % (other_field(field), group)


# Text box name -> group. The texts are stored together in one column, keyed by group.
GROUP_OTHERS = {group_other_name(o['key']): o['key'].split('.')[0]
                for o in QUESTIONS['filters']['options'] if o['key'].endswith('.' + OTHER)}


def clean_value(name, value):
    """The value to store for one input, or ValueError. `name` is a question field, its "_other" text or a group's "Other" text."""
    if name in GROUP_OTHERS:
        if not isinstance(value, str):
            raise ValueError(name)
        return value[:MAX_OTHER]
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
    return value[:MAX_TEXT]
