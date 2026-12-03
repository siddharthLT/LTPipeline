"""Segment 2 (Deal intelligence): the signals shown for a few companies (step 1) and what the brief on each is made from (step 2).
Signals come from the LunarTree news feed for each company (dates are shown relative to 3 December 2026); the profile and fit
criteria come from the Novel Biologics export in excellgenedata/. The one-line 'why' under each signal is written for Excellgene."""

SIGNAL_COMPANIES = [
    {
        "name": "Adagene",
        "short": "Adagene",
        "signals": [
            {
                "kind": "funding",
                "title": "Sanofi $8M investment closes after Phase 2 milestone",
                "why": "Strengthens capital for clinical and manufacturing scale-up",
                "when": "2 weeks ago",
                "source": "U.S. SEC Form 6-K"
            },
            {
                "kind": "trial",
                "title": "First patient dosed in ADG138 Phase 1 trial",
                "why": "New bispecific enters clinic; increases CMC demand",
                "when": "2 weeks ago",
                "source": "GlobeNewswire"
            },
            {
                "kind": "trial",
                "title": "Muzastotug + ivonescimab Phase 1 trial launched",
                "why": "Expands pipeline with new combination study",
                "when": "2 weeks ago",
                "source": "GlobeNewswire"
            },
            {
                "kind": "trial",
                "title": "Completed enrollment in 60-patient Phase 2 muzastotug trial",
                "why": "Key milestone for registrational trial planning",
                "when": "3 weeks ago",
                "source": "GlobeNewswire"
            },
            {
                "kind": "trial",
                "title": "First patient dosed in muzastotug + INCA33890 Phase 1 study",
                "why": "Multiple combinations drive manufacturing needs",
                "when": "last month",
                "source": "GlobeNewswire"
            }
        ],
        "response": "Adagene is a strong near-term opportunity. Its lead masked anti-CTLA-4 antibody, muzastotug, finished Phase 2 enrollment on November 9, and a second bispecific, ADG138, has just entered the clinic. Sanofi's $8M closing adds funding, and there is no public sign of in-house GMP capacity. I've put the brief together.",
        "bullets": [
            "Muzastotug Phase 2 results are due in 1H 2027 and a Phase 3 is planned, so clinical supply planning starts now.",
            "Three combination studies (ivonescimab, INCA33890, pembrolizumab) multiply the material the program needs.",
            "ADG138, a double-masked bispecific, dosed its first patient on November 19, adding a second molecule to manufacture.",
            "Funding is in place: Sanofi's $25M investment is now fully closed, after a $70M public offering in April."
        ],
        "profile": [
            [
                "Headquarters",
                "Jiangsu, China"
            ],
            [
                "Employees",
                "140"
            ],
            [
                "Founded",
                "2012"
            ],
            [
                "Stage",
                "Phase 2"
            ],
            [
                "Funding",
                "Public (Nasdaq, FRA:978); Most recent: $70M public offering (April 2026)"
            ],
            [
                "Modalities",
                "Monoclonal Antibody (mAb), Bispecific Antibody, Antibody-Drug Conjugate (ADC)"
            ],
            [
                "Therapeutic areas",
                "Oncology"
            ]
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": False,
                "why": "Adagene’s lead programs are monoclonal antibodies, including masked anti-CTLA-4 and anti-CD137 candidates."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Adagene has multiple antibody immunotherapy candidates in Phase 1/2 clinical trials, as confirmed by recent pipeline and conference updates."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Adagene develops proprietary antibody therapeutics and does not offer CDMO services, cell line development, or proprietary expression platforms as a service."
            },
            {
                "criterion": "Protein Expression Capacity Gap",
                "ok": True,
                "why": "There is no public disclosure of in-house GMP manufacturing; Adagene has a history of outsourcing manufacturing and development activities."
            },
            {
                "criterion": "Sufficient Funding",
                "ok": True,
                "why": "The company completed a $70 million public offering in April 2026 and reported a cash runway into late 2027, providing ample capital for CDMO engagement."
            },
            {
                "criterion": "Service Focus",
                "ok": True,
                "why": "Adagene is a clinical-stage biotechnology company focused on antibody-based immunotherapies."
            }
        ]
    },
    {
        "name": "Avenzo Therapeutics, Inc.",
        "short": "Avenzo",
        "signals": [
            {
                "kind": "funding",
                "title": "Reverse merger with Rallybio closes with $215M financing",
                "why": "Public-company structure and fresh capital to fund the pipeline",
                "when": "1 week ago",
                "source": "U.S. SEC filing"
            },
            {
                "kind": "trial",
                "title": "AVZO-1418 ADC shows 63% response rate in EGFR-mutant NSCLC",
                "why": "Early ADC data supports a rapid, global expansion plan",
                "when": "2 weeks ago",
                "source": "BusinessWire"
            },
            {
                "kind": "trial",
                "title": "AVZO-023 Phase 1 results in HR+/HER2- breast cancer",
                "why": "Preliminary data ahead of a SABCS poster on December 9",
                "when": "1 week ago",
                "source": "BioSpace"
            },
            {
                "kind": "people",
                "title": "Herb Cross appointed Chief Financial Officer",
                "why": "New finance leader as the company scales up",
                "when": "1 week ago",
                "source": "Chemistry & Industry"
            },
            {
                "kind": "event",
                "title": "Fireside chat at Piper Sandler Healthcare Conference",
                "why": "Management in front of investors on December 1",
                "when": "1 week ago",
                "source": "BusinessWire"
            }
        ],
        "response": "Avenzo looks timely. It closed a reverse merger with Rallybio on November 20 with $215M of new financing, and its EGFR/HER3 bispecific ADC, AVZO-1418, reported a 63% response rate in EGFR-mutant lung cancer on November 18. A rapid global expansion plan means supply decisions are coming. Here is the brief.",
        "bullets": [
            "$215M raised before closing, and pro forma cash of about $266.9M, so funding is not a constraint.",
            "AVZO-1418, an EGFR/HER3 bispecific ADC, is moving into a rapid development plan across multiple tumor types.",
            "A second program, AVZO-023, presents at SABCS on December 9, and a CDK2 inhibitor is behind it.",
            "A new CFO and a public listing point to a company building up, with HQ now in San Diego."
        ],
        "profile": [
            [
                "Headquarters",
                "California, United States"
            ],
            [
                "Employees",
                "45–60"
            ],
            [
                "Founded",
                "2022"
            ],
            [
                "Stage",
                "Phase 2"
            ],
            [
                "Funding",
                "Series B (Private)"
            ],
            [
                "Modalities",
                "Small Molecule, Antibody-Drug Conjugate (ADC)"
            ],
            [
                "Therapeutic areas",
                "Oncology"
            ]
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Avenzo's pipeline includes a Nectin4/TROP2 bispecific antibody-drug conjugate, which directly aligns with the 'Bispecific Antibody' modality targeted by ExcellGene."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapy-area agnostic, and Avenzo's focus on oncology falls within the broad therapeutic areas served."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Avenzo has multiple assets in Phase 1 and at least one in Phase 1/2 clinical development."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Avenzo is a clinical-stage biotechnology company developing therapeutic biologics (not diagnostics or devices), making it a direct fit for ExcellGene's customer profile."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Avenzo is not a CDMO, cell line development provider, or proprietary expression platform vendor."
            }
        ]
    },
    {
        "name": "Zai Lab",
        "short": "Zai Lab",
        "signals": [
            {
                "kind": "commercial",
                "title": "Five medicines included on China’s 2026 reimbursement list",
                "why": "Wider access raises commercial supply demand in China",
                "when": "3 weeks ago",
                "source": "BusinessWire"
            },
            {
                "kind": "trial",
                "title": "First-in-human ZL-1503 data presented at ACAAI",
                "why": "Long-acting bispecific supports less frequent dosing",
                "when": "3 weeks ago",
                "source": "BusinessWire"
            },
            {
                "kind": "trial",
                "title": "Updated zocilurtatug pelitecan data; U.S. accelerated approval planned",
                "why": "DLL3 ADC moves toward a possible U.S. filing",
                "when": "4 weeks ago",
                "source": "BusinessWire"
            },
            {
                "kind": "trial",
                "title": "Zocilurtatug pelitecan + Tecentriq Phase 1 data at ESMO",
                "why": "Combination data builds the case for larger ADC supply",
                "when": "last month",
                "source": "Fierce Pharma"
            },
            {
                "kind": "funding",
                "title": "$250M PIPE financing to support global ADC development",
                "why": "Capital for global development of its DLL3 ADC",
                "when": "last month",
                "source": "BusinessWire"
            }
        ],
        "response": "Zai Lab has several things moving at once. It raised about $250M in October to push its DLL3 ADC, zocilurtatug pelitecan, plans a possible U.S. accelerated approval filing, and added five medicines to China's 2026 reimbursement list. A bispecific, ZL-1503, also reported first-in-human data. Here is the brief.",
        "bullets": [
            "Zocilurtatug pelitecan is heading to a possible U.S. accelerated approval and a global Phase 3 in 2027.",
            "ZL-1503, a long-acting IL-13/IL-31Rα bispecific, has a 40–50 day half-life and enters patient cohorts in 1H 2027.",
            "Five commercial medicines on China's reimbursement list from January 1, 2027 raise ongoing supply needs.",
            "About $250M raised in October, led by TCGX, with a broad group of healthcare funds."
        ],
        "profile": [
            [
                "Headquarters",
                "Shanghai, China"
            ],
            [
                "Employees",
                "1,781"
            ],
            [
                "Founded",
                "2014"
            ],
            [
                "Stage",
                "Approved"
            ],
            [
                "Funding",
                "Public (NASDAQ: ZLAB, HKEX: 9688)"
            ],
            [
                "Modalities",
                "Small Molecule, Monoclonal Antibody (mAb), Bispecific Antibody, Antibody-Drug Conjugate (ADC), Recombinant Protein / Peptide, Medical Device"
            ],
            [
                "Therapeutic areas",
                "Oncology, Immunology, Neurology"
            ]
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Zai Lab develops and commercializes biologics including monoclonal antibodies, bispecifics, and fusion proteins, all of which are relevant to ExcellGene's CHOExpress® and HEKExpress®…"
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is agnostic to therapeutic area, and Zai Lab's focus on oncology, autoimmune, and infectious diseases is fully compatible with ExcellGene's service model."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Zai Lab has multiple assets in Phase 1, Phase 2, Phase 3, and commercial stages, indicating active development of biologics across the clinical spectrum."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Zai Lab is a global biopharmaceutical company developing and commercializing innovative therapeutics, qualifying as both a biotechnology and pharmaceutical company."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Zai Lab does not offer CDMO services or cell line development as a service, nor do they operate proprietary expression platforms for external clients."
            }
        ]
    },
    {
        "name": "Diagonal Therapeutics",
        "short": "Diagonal",
        "signals": [
            {
                "kind": "trial",
                "title": "DIAG723 preclinical results published in Science Translational Medicine",
                "why": "Supports the ongoing Phase 1/2 DIAMOND trial in HHT",
                "when": "yesterday",
                "source": "GlobeNewswire"
            },
            {
                "kind": "people",
                "title": "Jeremy Bender named Chair of the Board",
                "why": "Drug-development veteran joins as the program advances",
                "when": "last month",
                "source": "Company website"
            },
            {
                "kind": "trial",
                "title": "DIAG723 Phase 1/2 trial listed in adults with HHT",
                "why": "Three-part study includes a cohort with pulmonary hypertension",
                "when": "6 months ago",
                "source": "ClinicalTrials.gov"
            },
            {
                "kind": "people",
                "title": "Jonathan Piazza appointed Chief Financial Officer",
                "why": "Finance leader hired ahead of later-stage development",
                "when": "7 months ago",
                "source": "BioSpace"
            },
            {
                "kind": "funding",
                "title": "$125M Series B closes to advance DIAG723",
                "why": "Funds clinical development and the wider pipeline",
                "when": "9 months ago",
                "source": "Lathrop GPM"
            }
        ],
        "response": "Diagonal is earlier but well funded. Its bispecific clustering antibody, DIAG723, is in the Phase 1/2 DIAMOND trial for HHT, backed by a $125M Series B, and a peer-reviewed paper was published yesterday. There is no public sign of in-house GMP cell-line work. Here is the brief.",
        "bullets": [
            "DIAG723 is in the Phase 1/2 DIAMOND trial, enrolling up to 93 patients across three parts.",
            "Orphan drug designation from both the FDA and the EMA for HHT supports a focused path to the clinic.",
            "A $125M Series B and no public disclosure of in-house GMP cell-line work make an outsourced cell line likely.",
            "A new Board Chair and CFO this year show the company building toward later-stage development."
        ],
        "profile": [
            [
                "Headquarters",
                "Massachusetts, United States"
            ],
            [
                "Employees",
                "80+"
            ],
            [
                "Founded",
                "2022"
            ],
            [
                "Stage",
                "Phase 1"
            ],
            [
                "Funding",
                "Series B"
            ],
            [
                "Modalities",
                "Bispecific Antibody, Monoclonal Antibody (mAb)"
            ],
            [
                "Therapeutic areas",
                "Rare Diseases, Hematology, Cardiovascular"
            ]
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Diagonal Therapeutics develops disease-modifying clustering antibodies, which are a class of monoclonal antibodies."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapeutic-area agnostic, and Diagonal’s focus on severe genetic diseases, including hereditary hemorrhagic telangiectasia, fits the modality and molecule match required."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "The company’s lead program is IND-enabling and expects to enter Phase 1 trials in 2026."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Diagonal Therapeutics is a private biotechnology company developing therapeutic biologics for human use, not a diagnostics company, CRO, academic group, or CDMO."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "There is no evidence that Diagonal Therapeutics offers CDMO services, cell line development, or expression platforms to third parties."
            },
            {
                "criterion": "Protein Expression Capacity Gap",
                "ok": True,
                "why": "There is no public disclosure of internal GMP-grade cell line development or manufacturing capability."
            },
            {
                "criterion": "Sufficient Funding",
                "ok": True,
                "why": "Diagonal closed a $125 million Series B round in 2026, which provides ample resources to afford ExcellGene’s pricing for cell line development and related services."
            },
            {
                "criterion": "Service Focus",
                "ok": True,
                "why": "The company is focused on developing recombinant antibody therapeutics, which fits the biotechnology service category targeted by ExcellGene."
            },
            {
                "criterion": "Geographic Market Focus",
                "ok": True,
                "why": "Diagonal Therapeutics is headquartered in Cambridge, Massachusetts, USA, placing it in the North America priority market for ExcellGene."
            },
            {
                "criterion": "Regulated markets",
                "ok": True,
                "why": "There is no indication that Diagonal has a domestic-only focus; as a US-based, venture-backed biotech, it is likely to pursue FDA approval and potentially other regulated markets."
            }
        ]
    }
]

for _c, _d, _country in zip(SIGNAL_COMPANIES, ('adagene.com', 'avenzotx.com', 'zailaboratory.com', 'diagonaltx.com'), ('China', 'United States', 'China', 'United States')):
    _c['domain'], _c['country'] = _d, _country

# Segment 2, step 3: the emails. New pipeline: companies from the Novel Biologics workspace with their latest updates (LunarTree news feed).
NEW_PIPELINE = [
    {'name': 'crescent biopharma', 'updates': [('Prices $250M public offering', 'Dec 2, 2026'), ('Presents at Evercore and Piper Sandler conferences', 'Nov 23, 2026'),
                                              ('Outlines 2027 clinical milestones at Jefferies conference', 'Nov 18, 2026')]},
    {'name': 'T-Therapeutics', 'updates': [('Appoints Kirsty Crame Chief Development Officer', 'Nov 9, 2026'), ('Raises $133M Series B for its TCR-bispecific programs', 'Nov 7, 2026')]},
]
# Newsletter: this week's stories across the market, from the same news feed.
NEWSLETTER = {
    'stories': [
        {'tag': 'Deals', 'title': 'J&J to acquire Ollin Biosciences for $2.2B upfront', 'body': 'The deal for the eye-disease bispecific OLN324 can reach about $3.4B with milestones, and is expected to close by the end of 2026.', 'when': 'Nov 20'},
        {'tag': 'Financing', 'title': 'Crescent Biopharma prices a $250M public offering', 'body': 'Capital for its PD-1 × VEGF bispecific and two antibody-drug conjugates, which all moved into the clinic this year.', 'when': 'Dec 2'},
        {'tag': 'Financing', 'title': 'Avenzo closes its Rallybio merger with $215M raised', 'body': 'The combined company is listed, based in San Diego, and holds about $267M of pro forma cash.', 'when': 'Nov 20'},
    ],
    'numbers': [('$465M', 'raised by Crescent and Avenzo'), ('2', 'deals announced: J&J\u2013Ollin and Avenzo\u2013Rallybio'), ('2', 'investor conferences where accounts presented')],
    'events': [('Dec 1–2', 'Piper Sandler Healthcare Conference', 'Avenzo and Crescent both presented'), ('Dec 9', 'San Antonio Breast Cancer Symposium', 'Avenzo presents AVZO-023 data')],
}
