"""Segment 4 (Conference prep): the calendar (step 1), the companies at each conference (step 2) and the meeting brief for each (step 3).
CPHI Milan companies, fit and contacts come from the CPHI list export in excellgenedata/ (only people with a name are kept; emails are left out). Signals come from the
LunarTree news feed. BIO San Diego uses companies from the Novel Biologics export. The conference dates and who is attending are illustrative: the exports do not say."""

CPHI_COMPANIES = [
    {
        "name": "Jiangsu HengRui Medicine",
        "short": "HengRui",
        "domain": "hengrui.com",
        "country": "China",
        "fresh": 69,
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Jiangsu Hengrui Medicine develops monoclonal antibodies, biosimilars, and fusion proteins, all of which are core modalities targeted by ExcellGene."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapeutic-area agnostic, and Jiangsu Hengrui Medicine’s focus on oncology, immunology, and related diseases is within the high-probability match space for ExcellGene’s…"
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "The company has multiple biologics in Phase 3, Phase 2, Phase 1, and preclinical development, making it an active developer of recombinant proteins and biosimilars in the relevant…"
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Jiangsu Hengrui Medicine is a pharmaceutical company that develops and manufactures therapeutic biologics, including monoclonal antibodies and biosimilars, thus fitting the target…"
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "The company is not a CDMO, cell line development provider, or proprietary expression platform vendor."
            }
        ],
        "profile": [
            [
                "Headquarters",
                "Jiangsu, China"
            ],
            [
                "Employees",
                "28,000+"
            ],
            [
                "Founded",
                "1970"
            ],
            [
                "Stage",
                "Approved"
            ],
            [
                "Funding",
                "Public (SSE: 600276, HKSE: 600276)"
            ],
            [
                "Therapeutic areas",
                "Oncology, Metabolic Disorders, Cardiovascular"
            ]
        ],
        "contacts": [
            {
                "name": "Zhang Chen",
                "title": "Head of Manufacturing"
            }
        ],
        "signals": [
            {
                "title": "Phase 3 PET/CT diagnostic study of HRS-1738 begins",
                "when": "yesterday",
                "source": "ClinicalTrials.gov"
            },
            {
                "title": "Phase 2 HRS-4642 combination reaches 87% response in pancreatic cancer",
                "when": "3 days ago",
                "source": "BioSpace"
            },
            {
                "title": "Submits China marketing application for MRI contrast agent HRS-9231",
                "when": "4 days ago",
                "source": "VCBeat Health"
            }
        ],
        "points": [
            "It develops monoclonal antibodies, biosimilars and fusion proteins, all made in mammalian cells, which is Excellgene’s core work.",
            "New data at ESMO and a China filing this week show a pipeline moving on several fronts, so new molecules will need cell lines.",
            "Start with Zhang Chen, Head of Manufacturing, on capacity for new biologics, rather than the board-level contacts."
        ],
        "response": "HengRui is the biggest account on the CPHI list, with 69 fresh signals. Its biologics fit Excellgene’s work and it is not a competitor. The right opener is manufacturing, with Zhang Chen. Here is your meeting brief."
    },
    {
        "name": "Teva",
        "short": "Teva",
        "domain": "tevapharm.com",
        "country": "Israel",
        "fresh": 66,
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Teva develops biosimilars and monoclonal antibodies, and their pipeline includes recombinant biologics expressed in CHO and HEK cell lines."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapeutic-area agnostic, and Teva’s pipeline covers immunology, neurology, oncology, and other indications, all of which qualify if the modality is a fit."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Teva is actively developing biologics and biosimilars with assets in Phase 2 clinical trials, which is well within the target window for CDMO engagement."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Teva is a global pharmaceutical and biopharmaceutical company developing and manufacturing therapeutic biologics, including biosimilars and innovative medicines."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Teva is not a CDMO or cell line development service provider but a developer of its own drug products, so it is not a direct competitor to ExcellGene."
            }
        ],
        "profile": [
            [
                "Headquarters",
                "Tel Aviv, Israel"
            ],
            [
                "Employees",
                "37,000"
            ],
            [
                "Founded",
                "1935"
            ],
            [
                "Stage",
                "Approved"
            ],
            [
                "Funding",
                "Public"
            ],
            [
                "Therapeutic areas",
                "Immunology, Neurology, Psychiatry"
            ]
        ],
        "contacts": [
            {
                "name": "Kavita Aiyer",
                "title": "Head of CMC RA Biologics/ Vaccine/ Senior Director"
            },
            {
                "name": "Mike Ugwoke",
                "title": "Sr. Director | Head of Manufacturing Excellence"
            },
            {
                "name": "Pritam Roy",
                "title": "Director, Cell Culture Process Development"
            }
        ],
        "signals": [
            {
                "title": "Launches the first U.S. generic Flovent HFA",
                "when": "1 week ago",
                "source": "Cipla press release"
            },
            {
                "title": "Chief Medical Officer to leave for a Takeda R&D role",
                "when": "2 days ago",
                "source": "Fierce Pharma"
            }
        ],
        "points": [
            "Teva develops biosimilars and monoclonal antibodies, and its pipeline includes recombinant biologics, with assets in Phase 2.",
            "It has a dedicated cell culture process development team, led by Pritam Roy, so the technical conversation can go straight to cell lines.",
            "A change at the top of medical leadership is worth a mention, but keep the meeting on CMC with Kavita Aiyer."
        ],
        "response": "Teva is a clear fit on every criterion and has a named CMC lead for biologics. Its CMO is moving to Takeda, but that should not change the manufacturing conversation. Here is your meeting brief."
    },
    {
        "name": "Viatris",
        "short": "Viatris",
        "domain": "viatris.com",
        "country": "United States",
        "fresh": 29,
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Viatris is a leading developer and manufacturer of biosimilars, monoclonal antibodies, and other complex biologics."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "Viatris is therapy-area agnostic, with a portfolio spanning oncology, immunology, cardiovascular, and more."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Viatris has multiple biologics and biosimilars in clinical development and commercial stages, including recent regulatory milestones and product launches."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Viatris is a global pharmaceutical company developing and manufacturing therapeutic biologics, including biosimilars and monoclonal antibodies."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Viatris is not a CDMO or cell line development platform competitor."
            }
        ],
        "profile": [
            [
                "Headquarters",
                "Pennsylvania, United States"
            ],
            [
                "Employees",
                "Approximately 37,000"
            ],
            [
                "Founded",
                "2020"
            ],
            [
                "Stage",
                "Approved"
            ],
            [
                "Funding",
                "Public (Nasdaq: VTRS)"
            ],
            [
                "Therapeutic areas",
                "Pain, Cardiovascular, Immunology"
            ]
        ],
        "contacts": [
            {
                "name": "Wei Yu",
                "title": "CMO and Head of Clinical Research, Greater China Region"
            },
            {
                "name": "Ash Patel",
                "title": "Global Head, Regulatory CMC (Biologics) & GRL"
            },
            {
                "name": "Dilip Kaklij",
                "title": "Senior Director (AVP) - HOD: Manufacturing Science & Technology"
            }
        ],
        "signals": [
            {
                "title": "Completes $1.65B acquisition of Pacira BioSciences",
                "when": "2 weeks ago",
                "source": "PR Newswire"
            },
            {
                "title": "Signs a TB medicines manufacturing MoU in Brazil",
                "when": "2 weeks ago",
                "source": "TB Alliance"
            },
            {
                "title": "Named Cadillac F1 Team’s pharmaceutical partner from 2027",
                "when": "2 weeks ago",
                "source": "Fierce Pharma"
            }
        ],
        "points": [
            "Viatris develops and manufactures biosimilars and monoclonal antibodies, and has several biologics in clinical development.",
            "The Pacira deal adds products to integrate and may shift priorities, so ask how biologics are being planned.",
            "Meet Ash Patel (regulatory CMC for biologics) and Dilip Kaklij (manufacturing science) rather than the clinical contacts."
        ],
        "response": "Viatris is a good fit and fully funded after closing the Pacira deal. Its biologics team has named CMC and manufacturing science leads. Here is your meeting brief."
    },
    {
        "name": "LG Chem",
        "short": "LG Chem",
        "domain": "lgchem.com",
        "country": "South Korea",
        "fresh": 13,
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "LG Chem develops recombinant proteins and monoclonal antibodies using CHO and HEK platforms, including fusion proteins and novel biologics."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "LG Chem operates across multiple therapeutic areas, including oncology, metabolic diseases, and immunology, which are all eligible under ExcellGene's therapy-area agnostic targeting."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "LG Chem has active biologics programs in Phase 1, Phase 2, Phase 3, and commercial/approved stages, indicating ongoing development of recombinant proteins and antibodies."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "LG Chem is a global pharmaceutical and biotechnology company developing therapeutic biologics, including monoclonal antibodies and fusion proteins."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "LG Chem is not a CDMO or proprietary cell line provider competing with ExcellGene; they are a drug developer with a focus on biologics and could be a customer for cell line development…"
            }
        ],
        "profile": [
            [
                "Headquarters",
                "Seoul, South Korea"
            ],
            [
                "Employees",
                "17,389"
            ],
            [
                "Founded",
                "1947"
            ],
            [
                "Stage",
                "Approved"
            ],
            [
                "Funding",
                "Public (KRX: 051910)"
            ],
            [
                "Therapeutic areas",
                "Oncology, Metabolic Disorders, Infectious Diseases"
            ]
        ],
        "contacts": [
            {
                "name": "Seung-Yun",
                "title": "Head of Global Commercialization"
            },
            {
                "name": "Seokkoo",
                "title": "Vice President"
            }
        ],
        "signals": [
            {
                "title": "Plans KRW 15 trillion of R&D investment through 2035, including cancer drugs",
                "when": "1 week ago",
                "source": "Korea Times"
            },
            {
                "title": "Expands its bivamelagon license with Rhythm to about $855M in potential value",
                "when": "4 weeks ago",
                "source": "MMM Online"
            }
        ],
        "points": [
            "LG Chem develops recombinant proteins and monoclonal antibodies on CHO and HEK platforms, which matches Excellgene’s work.",
            "A KRW 15 trillion R&D plan through 2035 points to more programs and more partners over the next few years.",
            "The contacts on file are senior but not technical, so ask for an introduction to CMC or process development."
        ],
        "response": "LG Chem fits on every criterion and has just announced a very large R&D investment. The contacts we hold are commercial and executive, so the goal for the meeting is an introduction to the technical team. Here is your meeting brief."
    }
]

# The calendar: a year by month. 'tracked' conferences open the next step; the others are only shown. Month-level, illustrative.
YEAR = 2027
CALENDAR = [
    ('Jan', [{'name': 'J.P. Morgan Healthcare Conference', 'city': 'San Francisco'}]),
    ('Feb', []),
    ('Mar', []),
    ('Apr', [{'name': 'AACR Annual Meeting', 'city': ''}]),
    ('May', [{'name': 'PEGS Boston', 'city': 'Boston'}]),
    ('Jun', [{'name': 'BIO International Convention', 'city': 'San Diego', 'id': 'bio-san-diego', 'short': 'BIO San Diego'}, {'name': 'ASCO Annual Meeting', 'city': 'Chicago'}]),
    ('Jul', []),
    ('Aug', []),
    ('Sep', [{'name': 'BioProcess International', 'city': 'Boston'}]),
    ('Oct', [{'name': 'CPHI Worldwide', 'city': 'Milan', 'id': 'cphi-milan', 'short': 'CPHI Milan'}]),
    ('Nov', [{'name': 'BIO-Europe', 'city': ''}]),
    ('Dec', [{'name': 'San Antonio Breast Cancer Symposium', 'city': 'San Antonio'}]),
]
CONFERENCES = [
    {'id': 'cphi-milan', 'name': 'CPHI Milan', 'when': 'Oct %d' % YEAR, 'city': 'Milan, Italy', 'about': 'Pharma ingredients, biologics and contract manufacturing'},
    {'id': 'bio-san-diego', 'name': 'BIO San Diego', 'when': 'Jun %d' % YEAR, 'city': 'San Diego, USA', 'about': 'Biotech partnering and investment'},
]
