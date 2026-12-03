"""Companies shown in the demo (Finding opportunities). A snapshot of the ExcellGene exports in excellgenedata/
(Novel Biologics and Biosimilars, companies.csv), so the demo does not read that folder. `fit` is each company-fit
criterion that was assessed: whether the company meets it, and the written justification.

COMPANIES: the Novel Biologics workspace (step 1) and the companies assessed in step 3.
PROMPTS: the suggested searches in step 2, each with the companies it finds."""

COMPANIES = [
    {
        "name": "Avenzo Therapeutics, Inc.",
        "domain": "avenzotx.com",
        "region": "California",
        "country": "United States",
        "geography": "North America",
        "modalities": [
            "Small Molecule",
            "Antibody-Drug Conjugate (ADC)"
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Avenzo's pipeline includes a Nectin4/TROP2 bispecific antibody-drug conjugate, which directly aligns with the 'Bispecific Antibody' modality targeted by ExcellGene. The company also develops small molecule inhibitors, but the bispecific ADC is the most relevant for ExcellGene's platform offering."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapy-area agnostic, and Avenzo's focus on oncology falls within the broad therapeutic areas served. Oncology is a high-probability area for clone library matches and is explicitly prioritized in ExcellGene's strategy."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Avenzo has multiple assets in Phase 1 and at least one in Phase 1/2 clinical development. This matches the target window for CDMO engagement and indicates active biologics programs."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Avenzo is a clinical-stage biotechnology company developing therapeutic biologics (not diagnostics or devices), making it a direct fit for ExcellGene's customer profile."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Avenzo is not a CDMO, cell line development provider, or proprietary expression platform vendor. It is a pure-play biotech developing its own therapeutic assets."
            }
        ]
    },
    {
        "name": "Ollin Biosciences, Inc.",
        "domain": "ollin.bio",
        "region": "Texas",
        "country": "United States",
        "geography": "North America",
        "modalities": [
            "Bispecific Antibody"
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "There is no public evidence specifying the modality platform (e.g., CHOExpress®, HEKExpress®, or biosimilar) for Ollin's lead assets. The company develops biologic therapies for ophthalmology, but the expression system or molecule format is not disclosed in available sources. Based on this, a technical match cannot be confirmed or excluded; the company remains a potential fit pending further data."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapeutic-area agnostic, and Ollin's focus on vision-threatening diseases, including ophthalmology indications such as DME and AMD, falls within the relevant scope for biologics CDMO services."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Ollin is advancing OLN324 into global Phase 3 studies for DME and wet AMD, and intends to begin human trials for OLN102 within the year. This confirms active biologics development in the relevant clinical window."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Ollin Biosciences is a clinical-stage biopharmaceutical company developing innovative biologic therapies. It is not a diagnostics, device, or small-molecule-only company."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Ollin Biosciences is not a CDMO, cell line development provider, or expression platform vendor. It is a drug development company and does not appear on any competitive exclusion lists."
            }
        ]
    },
    {
        "name": "LigaChem Biosciences, Inc.",
        "domain": "ligachembio.com",
        "region": "Daejeon",
        "country": "South Korea",
        "geography": "Asia",
        "modalities": [
            "Antibody-Drug Conjugate (ADC)",
            "Small Molecule",
            "Vaccines"
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": False,
                "why": "LigaChem’s pipeline is focused on monoclonal antibody-based ADCs, including HER2, CLDN18.2, ROR1, and BCMA targets."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "LigaChem has multiple clinical and preclinical ADC programs, including LCB14 (Phase 3), LCB02A (Phase 1/2), and BCMA ADCs in preclinical development."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "LigaChem is a clinical-stage biopharmaceutical developer, not a CDMO; it does not offer contract manufacturing or proprietary expression platforms to external clients."
            },
            {
                "criterion": "Protein Expression Capacity Gap",
                "ok": False,
                "why": "LigaChem has robust internal R&D and manufacturing capabilities for ADCs and biologics, as evidenced by global clinical trial launches and a dedicated ADC Research Institute."
            },
            {
                "criterion": "Sufficient Funding",
                "ok": True,
                "why": "LigaChem is publicly traded and receives significant milestone payments from pharma partners, indicating financial resources sufficient for CDMO engagement if needed."
            },
            {
                "criterion": "Service Focus",
                "ok": True,
                "why": "LigaChem is a clinical-stage biotechnology company developing ADCs and other biologics."
            }
        ]
    },
    {
        "name": "crescent biopharma",
        "domain": "crescentbiopharma.com",
        "region": "Massachusetts",
        "country": "United States",
        "geography": "North America",
        "modalities": [
            "Bispecific Antibody",
            "Antibody-Drug Conjugate (ADC)"
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "Crescent Biopharma's pipeline includes a PD-1 x VEGF bispecific antibody and other antibody-based therapeutics, which are typically expressed in CHO systems. These modalities align directly with ExcellGene's CHOExpress® platform and expansion focus on bispecifics and monoclonals."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapy-area agnostic, and Crescent Biopharma's focus on oncology (solid tumors) is fully compatible with the client's targeting parameters."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "Crescent Biopharma is a clinical-stage company with assets in active Phase 1 and Phase 2 trials, indicating ongoing biologics development within the key window for CDMO engagement."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "Crescent Biopharma is a biotechnology company developing therapeutic biologics for human use, fully matching the target company type for ExcellGene's services."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "Crescent Biopharma does not offer CDMO services, cell line development, or proprietary expression platforms; it is a drug developer and not a competitor to ExcellGene."
            },
            {
                "criterion": "Protein Expression Capacity Gap",
                "ok": True,
                "why": "There is no evidence that Crescent Biopharma has internal GMP-grade mammalian cell line development or manufacturing capability. The company relies on external partnerships, as demonstrated by its collaboration with Kelun-Biotech."
            },
            {
                "criterion": "Sufficient Funding",
                "ok": True,
                "why": "Crescent Biopharma is a publicly traded company (Nasdaq: CBIO) and recently completed a $185 million private placement, indicating more than sufficient funding for ExcellGene's service pricing."
            },
            {
                "criterion": "Service Focus",
                "ok": True,
                "why": "Crescent Biopharma operates as a biotechnology and pharmaceutical company with a pipeline of therapeutic biologics, and does not focus on diagnostics or academic research."
            },
            {
                "criterion": "Geographic Market Focus",
                "ok": True,
                "why": "Crescent Biopharma is headquartered in Waltham, Massachusetts, placing it squarely in the North America priority market for ExcellGene."
            },
            {
                "criterion": "Regulated markets",
                "ok": True,
                "why": "The company's stated strategy includes global development and commercialization of oncology therapeutics, with clear intent to file in regulated markets such as the US and EU."
            }
        ]
    },
    {
        "name": "Adagene",
        "domain": "adagene.com",
        "region": "Jiangsu",
        "country": "China",
        "geography": "Asia",
        "modalities": [
            "Monoclonal Antibody (mAb)",
            "Bispecific Antibody",
            "Antibody-Drug Conjugate (ADC)"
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
        "name": "T-Therapeutics",
        "domain": "t-therapeutics.com",
        "region": "England",
        "country": "United Kingdom",
        "geography": "Europe",
        "modalities": [
            "Bispecific Antibody"
        ],
        "fit": [
            {
                "criterion": "Modality Focus",
                "ok": True,
                "why": "T-Therapeutics is developing soluble TCR-based bispecifics and fusion protein formats, which are complex biologics directly relevant to ExcellGene's CHO/HEK platform capabilities."
            },
            {
                "criterion": "Therapeutic Area Focus",
                "ok": True,
                "why": "ExcellGene is therapy-area agnostic, and T-Therapeutics focuses on oncology and autoimmune diseases, both of which are high-priority areas for clone matching."
            },
            {
                "criterion": "Development Stage",
                "ok": True,
                "why": "The company's lead programs are in preclinical development, which is a qualifying stage for CDMO engagement and aligns with ExcellGene's target window."
            },
            {
                "criterion": "Company Type",
                "ok": True,
                "why": "T-Therapeutics is a private biotechnology company focused on the development of therapeutic biologics for human disease."
            },
            {
                "criterion": "Not a Competitor",
                "ok": True,
                "why": "T-Therapeutics is a drug developer and does not provide CDMO or cell line development services, nor does it compete with ExcellGene's business model."
            },
            {
                "criterion": "Protein Expression Capacity Gap",
                "ok": True,
                "why": "There is no evidence that T-Therapeutics has internal GMP-grade mammalian cell line development or manufacturing; the company is focused on R&D and relies on external partners for manufacturing."
            },
            {
                "criterion": "Sufficient Funding",
                "ok": True,
                "why": "T-Therapeutics has raised $91 million in Series A funding from top-tier investors, indicating sufficient resources to engage premium CDMO services."
            },
            {
                "criterion": "Service Focus",
                "ok": True,
                "why": "The company develops next-generation TCR-based biologics, fitting the biotechnology category and aligning with ExcellGene’s service focus."
            },
            {
                "criterion": "Geographic Market Focus",
                "ok": True,
                "why": "T-Therapeutics is headquartered in Cambridge, United Kingdom, placing it squarely within ExcellGene's primary European target market."
            },
            {
                "criterion": "Regulated markets",
                "ok": True,
                "why": "As a UK-based biotech with blue-chip investors and a stated goal to develop transformative therapies, T-Therapeutics is targeting regulated markets including the US and EU."
            }
        ]
    }
]

PROMPTS = [
    {
        "text": "Find biotechnology companies in North America with Phase 2 or later biologics programs lacking internal protein expression capacity",
        "companies": [
            {
                "name": "crescent biopharma",
                "domain": "crescentbiopharma.com",
                "region": "Massachusetts",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Crescent Biopharma's pipeline includes a PD-1 x VEGF bispecific antibody and other antibody-based therapeutics, which are typically expressed in CHO systems. These modalities align directly with ExcellGene's CHOExpress® platform and expansion focus on bispecifics and monoclonals."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and Crescent Biopharma's focus on oncology (solid tumors) is fully compatible with the client's targeting parameters."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Crescent Biopharma is a clinical-stage company with assets in active Phase 1 and Phase 2 trials, indicating ongoing biologics development within the key window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Crescent Biopharma is a biotechnology company developing therapeutic biologics for human use, fully matching the target company type for ExcellGene's services."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Crescent Biopharma does not offer CDMO services, cell line development, or proprietary expression platforms; it is a drug developer and not a competitor to ExcellGene."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no evidence that Crescent Biopharma has internal GMP-grade mammalian cell line development or manufacturing capability. The company relies on external partnerships, as demonstrated by its collaboration with Kelun-Biotech."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "Crescent Biopharma is a publicly traded company (Nasdaq: CBIO) and recently completed a $185 million private placement, indicating more than sufficient funding for ExcellGene's service pricing."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "Crescent Biopharma operates as a biotechnology and pharmaceutical company with a pipeline of therapeutic biologics, and does not focus on diagnostics or academic research."
                    },
                    {
                        "criterion": "Geographic Market Focus",
                        "ok": True,
                        "why": "Crescent Biopharma is headquartered in Waltham, Massachusetts, placing it squarely in the North America priority market for ExcellGene."
                    },
                    {
                        "criterion": "Regulated markets",
                        "ok": True,
                        "why": "The company's stated strategy includes global development and commercialization of oncology therapeutics, with clear intent to file in regulated markets such as the US and EU."
                    }
                ]
            },
            {
                "name": "Coherus Oncology",
                "domain": "coherus.com",
                "region": "California",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Monoclonal Antibody (mAb)"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Coherus Oncology develops and commercializes monoclonal antibodies (LOQTORZI, UDENYCA), biosimilars (UDENYCA, CHS-0214), and has investigational fusion and bispecific antibodies (pasritamig, casdozokitug, tagmokitug) in its pipeline. These modalities align directly with ExcellGene's targeting parameters."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and Coherus Oncology's focus on immuno-oncology and solid tumors is fully compatible with the service offering. Oncology is a high-probability area for clone library matches."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Coherus Oncology has an approved product (LOQTORZI), multiple Phase 1 and Phase 2 clinical trials ongoing (casdozokitug, tagmokitug, pasritamig), and a history of advancing biosimilars through clinical development."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Coherus Oncology is a publicly traded biopharmaceutical company developing and commercializing therapeutic biologics for human use."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Coherus Oncology does not offer CDMO services, cell line development, or proprietary expression platforms to third parties. It is a drug developer, not a contract manufacturer or direct competitor to ExcellGene."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "Coherus Oncology relies on external alliances for manufacturing and does not disclose internal GMP-grade mammalian cell line development or manufacturing capabilities. They have partnered with external CDMOs and license platforms from companies like Selexis for some biosimilar programs, indicating a capacity gap for new assets."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "Coherus Oncology is publicly traded with a market cap over $200M and had $105M in cash and investments at the end of Q2 2026. It has also recently completed public offerings and reduced debt, indicating sufficient funding for CDMO services."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "As a biopharmaceutical company focused on developing and commercializing biologics and biosimilars, Coherus Oncology fits both the Biotechnology and Pharmaceuticals service categories."
                    },
                    {
                        "criterion": "Geographic Market Focus",
                        "ok": True,
                        "why": "Coherus Oncology is headquartered in the United States and operates primarily in North America, a priority market for ExcellGene."
                    },
                    {
                        "criterion": "Regulated markets",
                        "ok": True,
                        "why": "Coherus Oncology has a stated intent and record of filing in the US and other regulated markets, as evidenced by the approval and commercialization of LOQTORZI and biosimilar programs in the US and partnerships for ex-US markets."
                    }
                ]
            },
            {
                "name": "Sutro Biopharma, Inc.",
                "domain": "sutrobio.com",
                "region": "California",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Antibody-Drug Conjugate (ADC)"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "Their primary modality is antibody-based therapeutics, including monoclonal antibodies, ADCs, and bispecifics."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Sutro maintains an active pipeline of clinical-stage biologics, including antibody-drug conjugates and bispecific antibodies in oncology."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Sutro Biopharma is a clinical-stage developer of oncology therapeutics and does not offer CDMO services, cell line development, or proprietary expression platforms to third parties."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "Sutro is exiting its internal GMP manufacturing facility by the end of 2025, indicating a shift to reliance on external partners for manufacturing and protein expression."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "Sutro raised $110 million in a public offering in February 2026, providing sufficient capital for external CDMO engagement."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "Sutro Biopharma is a clinical-stage biotechnology company focused on developing novel oncology therapeutics."
                    }
                ]
            },
            {
                "name": "Aptevo Therapeutics",
                "domain": "aptevotherapeutics.com",
                "region": "Washington",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Bispecific Antibody",
                    "Radiopharmaceutical"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "The company's lead assets are multispecific and bispecific antibody-based immunotherapies, which fall under the monoclonal antibody modality relevant to ExcellGene's offering."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Aptevo has multiple active biologics programs, including multispecific immunotherapies in clinical trials, confirming an ongoing biologics pipeline."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Aptevo Therapeutics does not offer CDMO services, cell line development, or proprietary protein expression platforms to third parties. It is focused solely on developing its own pipeline."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no mention of internal GMP manufacturing or large-scale protein expression capabilities; as a clinical-stage biotech, Aptevo is likely to outsource these functions to CDMOs."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "As a publicly traded company with ongoing clinical trials, Aptevo has access to public markets and sufficient capital to engage CDMO partners for development and scale-up."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "Aptevo is a clinical-stage biotechnology company focused on developing multispecific immunotherapies for cancer."
                    }
                ]
            },
            {
                "name": "CytomX Therapeutics, Inc.",
                "domain": "cytomx.com",
                "region": "California",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Antibody-Drug Conjugate (ADC)",
                    "Recombinant Protein / Peptide",
                    "Bispecific Antibody",
                    "RNA Therapeutics"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "CytomX's main pipeline assets are conditionally activated monoclonal antibodies and bispecifics for cancer."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "CytomX maintains an active pipeline of clinical-stage biologics, including multiple conditionally activated antibody therapeutics in oncology."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "CytomX does not offer CDMO services, cell line development, or proprietary expression platforms for third parties; it is focused on internal oncology drug development."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "CytomX has a partnership-driven model and does not disclose large-scale internal manufacturing capacity, suggesting reliance on external partners for manufacturing."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "CytomX raised $100 million in a public offering in May 2025, providing significant capital for clinical development and manufacturing activities."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "CytomX is a clinical-stage biotechnology company focused on developing novel biologic drugs for oncology."
                    }
                ]
            }
        ]
    },
    {
        "text": "Find bispecific antibody companies in Asia that could outsource protein expression and cell line development",
        "companies": [
            {
                "name": "Adagene",
                "domain": "adagene.com",
                "region": "Jiangsu",
                "country": "China",
                "geography": "Asia",
                "modalities": [
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)"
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
                "name": "Zai Lab",
                "domain": "zailaboratory.com",
                "region": "Shanghai",
                "country": "China",
                "geography": "Asia",
                "modalities": [
                    "Small Molecule",
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)",
                    "Recombinant Protein / Peptide",
                    "Medical Device"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Zai Lab develops and commercializes biologics including monoclonal antibodies, bispecifics, and fusion proteins, all of which are relevant to ExcellGene's CHOExpress® and HEKExpress® platforms. Their pipeline includes biosimilars and complex biologics requiring advanced mammalian cell line development."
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
                        "why": "Zai Lab does not offer CDMO services or cell line development as a service, nor do they operate proprietary expression platforms for external clients. They are a drug developer and not a competitor to ExcellGene."
                    }
                ]
            },
            {
                "name": "ABL Bio",
                "domain": "ablbio.com",
                "region": "Seoul",
                "country": "South Korea",
                "geography": "Asia",
                "modalities": [
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "The company's primary modality is bispecific antibodies, a form of monoclonal antibody, for neurodegenerative and oncology indications."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "ABL Bio has multiple bispecific antibody programs in clinical and preclinical development, including Phase 1 trials."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "ABL Bio focuses on therapeutic development (bispecific antibodies) and does not provide CDMO services, cell line development, or proprietary expression platforms to external clients."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no evidence ABL Bio operates internal large-scale manufacturing; recent licensing and collaboration deals with Eli Lilly and others suggest reliance on partners for advanced development and manufacturing."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "ABL Bio received $40 million upfront and a $15 million equity investment from Eli Lilly in 2025, and is a public company, indicating substantial available capital for CDMO services."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "ABL Bio is a clinical-stage biotechnology company focused on the development of bispecific antibody therapeutics."
                    }
                ]
            },
            {
                "name": "GI Innovation",
                "domain": "gi-innovation.com",
                "region": "05855",
                "country": "South Korea",
                "geography": "Asia",
                "modalities": [
                    "Recombinant Protein / Peptide",
                    "Bispecific Antibody"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "Lead assets GI-101A and GI-102 are Fc-engineered fusion proteins, a key focus of the pipeline."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "The company is advancing multiple fusion protein biologics (GI-101A, GI-102) in clinical trials and has ongoing pipeline expansion."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "GI Innovation does not offer CDMO services or proprietary cell line platforms; its business model is focused on drug development, not service provision."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "GI Innovation has relied on external CDMOs (e.g., Samsung Biologics) for manufacturing and does not disclose internal GMP manufacturing capabilities."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "GI Innovation is a public company with recent funding rounds (e.g., 20 billion KRW in 2024) and ongoing capital market access."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "GI Innovation is a clinical-stage biotech developing recombinant protein therapeutics, not a pharmaceutical or diagnostics firm."
                    }
                ]
            },
            {
                "name": "Y-Biologics",
                "domain": "ybiologics.com",
                "region": "Daejeon",
                "country": "South Korea",
                "geography": "Asia",
                "modalities": [
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)",
                    "Recombinant Protein / Peptide"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": False,
                        "why": "The company's primary modality is monoclonal antibody drugs, as evidenced by their pipeline and research focus."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "The company maintains an active pipeline of antibody therapeutics and biologics, as detailed in their R&D pipeline and research focus."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Y-Biologics does not offer CDMO services, cell line development as a service, or proprietary expression platforms to third parties; it is focused on internal therapeutic development."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": False,
                        "why": "Y-Biologics advertises internal recombinant protein production capabilities, indicating in-house capacity for protein expression and process development."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "As a public company with recent capital raises (e.g., 35 billion KRW in 2025), Y-Biologics has sufficient resources for CDMO engagements if they chose to outsource."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "Y-Biologics is focused on the research and development of antibody therapeutics, classifying it as a biotechnology company."
                    }
                ]
            }
        ]
    },
    {
        "text": "Identify companies that recently filed INDs for monoclonal antibodies and have raised Series B funding indicating CDMO outsourcing needs",
        "companies": [
            {
                "name": "windward bio",
                "domain": "windwardbio.com",
                "region": "Basel-Stadt",
                "country": "Switzerland",
                "geography": "Europe",
                "modalities": [
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Windward Bio's pipeline includes WIN378, an anti-TSLP monoclonal antibody, and WIN027, a bispecific antibody. Both are modalities directly aligned with CHOExpress® platform capabilities and ExcellGene's targeting parameters."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic as long as the modality is a fit. Windward Bio focuses on immunology, specifically respiratory and dermatological diseases, which is compatible with ExcellGene's service offering."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Windward Bio's lead programs are in Phase 2/3 (WIN378) and Phase 1 (WIN027), indicating active clinical-stage biologics development within the relevant window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Windward Bio is a clinical-stage biotechnology company developing therapeutic biologics for human use and does not fall into excluded categories such as diagnostics, CRO, or CDMO."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Windward Bio does not offer CDMO services or proprietary cell line development platforms; it is a clinical-stage drug developer and not a competitor to ExcellGene."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no evidence that Windward Bio has internal GMP-grade mammalian cell line development or manufacturing capacity; the company is focused on R&D and clinical development, indicating reliance on external CDMOs."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "Windward Bio has raised $365M since 2025, including a recent $165M crossover round, which is more than sufficient to afford ExcellGene’s pricing for cell line and process development services."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "The company is categorized as a biotechnology firm focused on clinical-stage drug development in immunology, which is a direct match for ExcellGene’s service focus."
                    },
                    {
                        "criterion": "Geographic Market Focus",
                        "ok": True,
                        "why": "Windward Bio is headquartered in Basel, Switzerland, placing it in the European market, which is a primary target for ExcellGene."
                    },
                    {
                        "criterion": "Regulated markets",
                        "ok": True,
                        "why": "Windward Bio’s funding syndicate and clinical ambitions indicate a clear intent to pursue regulated markets in the US and EU, as is standard for Swiss-based biotech companies with global investor backing."
                    }
                ]
            },
            {
                "name": "Sanyou Biopharmaceuticals",
                "domain": "sanyoubio.com",
                "region": "Shanghai",
                "country": "China",
                "geography": "Asia",
                "modalities": [
                    "Antibody-Drug Conjugate (ADC)",
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Radiopharmaceutical",
                    "Recombinant Protein / Peptide"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Sanyou Biopharmaceuticals specializes in the development of innovative monoclonal antibodies and related biologics, which aligns directly with ExcellGene’s CHOExpress® and HEKExpress® platforms. The company also works on fusion proteins and radiopharmaceuticals, indicating a strong fit with the targeted modalities."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic; Sanyou’s pipeline includes ophthalmology, oncology, and radiopharmaceuticals, all of which are compatible with CHO/HEK-expressed biologics. There are no exclusionary factors in their therapeutic focus."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Sanyou Biopharmaceuticals has active biologics programs at Discovery, Preclinical, Phase 1, and Phase 3 stages. This breadth of development stages, including advanced clinical programs, demonstrates that they are an active biologics developer and a valid target for CDMO services."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Sanyou Biopharmaceuticals is a biotech company focused on R&D and development of therapeutic biologics, including monoclonal antibodies and fusion proteins. There is no indication that they are a diagnostics, device, or small-molecule-only company."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Sanyou is not a CDMO or proprietary expression platform competitor; it is a drug developer providing R&D and biologics development services. There is no evidence that it competes with ExcellGene in CDMO or cell line development services."
                    }
                ]
            },
            {
                "name": "Galux Inc",
                "domain": "galux.co.kr",
                "region": "08738",
                "country": "South Korea",
                "geography": "Asia",
                "modalities": [
                    "Bispecific Antibody",
                    "Monoclonal Antibody (mAb)",
                    "Recombinant Protein / Peptide"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Galux’s platform and pipeline focus on monoclonal and bispecific antibodies, as well as fusion proteins, developed using AI-driven protein design. These modalities directly align with ExcellGene’s targeting parameters."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and Galux’s pipeline covers oncology, autoimmune, and rare diseases, all of which are compatible with CHO/HEK-expressed biologics."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Galux’s most advanced internal and partnered biologics programs are in preclinical development, which is an ideal window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Galux is a biotechnology company focused on developing protein therapeutics using AI-driven discovery and design, fitting the target company type."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Galux does not offer CDMO services, cell line development, or proprietary expression platforms as a service; it is a therapeutic developer, not a competitor."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no evidence Galux has internal GMP-grade mammalian cell line development or manufacturing capacity; its focus is on AI-driven protein design and preclinical research, with no mention of commercial-scale manufacturing."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "With $68M in total funding and a recent $29M Series B, Galux is sufficiently funded for CDMO engagement at ExcellGene’s price points."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "Galux develops recombinant protein therapeutics through its AI platform and is not a diagnostics company, CRO, or CDMO."
                    },
                    {
                        "criterion": "Geographic Market Focus",
                        "ok": True,
                        "why": "Galux is headquartered in Seoul, South Korea, placing it squarely in the Asia Pacific priority market for ExcellGene."
                    },
                    {
                        "criterion": "Regulated markets",
                        "ok": True,
                        "why": "Galux has multiple international partnerships with global pharmaceutical companies and is collaborating on programs intended for regulated markets, including the US, EU, and Japan."
                    }
                ]
            },
            {
                "name": "Diagonal Therapeutics",
                "domain": "diagonaltx.com",
                "region": "Massachusetts",
                "country": "United States",
                "geography": "North America",
                "modalities": [
                    "Bispecific Antibody",
                    "Monoclonal Antibody (mAb)"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Diagonal Therapeutics develops disease-modifying clustering antibodies, which are a class of monoclonal antibodies. Their platform and lead programs focus on antibody therapeutics, aligning with ExcellGene’s monoclonal antibody modality category."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapeutic-area agnostic, and Diagonal’s focus on severe genetic diseases, including hereditary hemorrhagic telangiectasia, fits the modality and molecule match required. There are no therapeutic area exclusions."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "The company’s lead program is IND-enabling and expects to enter Phase 1 trials in 2026. This places Diagonal squarely in the preclinical to early clinical (Phase 1) window, which is ideal for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Diagonal Therapeutics is a private biotechnology company developing therapeutic biologics for human use, not a diagnostics company, CRO, academic group, or CDMO."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "There is no evidence that Diagonal Therapeutics offers CDMO services, cell line development, or expression platforms to third parties. The company is a therapeutic developer, not a competitor."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no public disclosure of internal GMP-grade cell line development or manufacturing capability. Diagonal’s recent large Series B raise and clinical plans suggest reliance on external CDMOs for manufacturing."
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
                        "why": "There is no indication that Diagonal has a domestic-only focus; as a US-based, venture-backed biotech, it is likely to pursue FDA approval and potentially other regulated markets. No evidence suggests otherwise."
                    }
                ]
            },
            {
                "name": "kainova therapeutics",
                "domain": "kainovatx.com",
                "region": "Quebec",
                "country": "Canada",
                "geography": "North America",
                "modalities": [
                    "Monoclonal Antibody (mAb)",
                    "Small Molecule"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Kainova's lead clinical candidate, DT-7012, is an anti-CCR8 monoclonal antibody, which directly matches the 'Monoclonal Antibody' modality relevant to ExcellGene's CHO/HEK platform focus."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic and Kainova's focus on immuno-oncology and inflammation falls within the broad qualifying scope. Oncology is a high-probability match for clone library overlap."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Kainova is dosing patients in a Phase I/II trial, which matches the preferred preclinical to Phase 2 development window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Kainova is a privately held, clinical-stage biopharmaceutical company developing therapeutic biologics for human use, fitting the target customer profile."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Kainova does not offer CDMO services or proprietary cell line development platforms; it is a drug developer and not a competitor to ExcellGene."
                    },
                    {
                        "criterion": "Protein Expression Capacity Gap",
                        "ok": True,
                        "why": "There is no evidence that Kainova has internal GMP-grade mammalian cell line development or manufacturing capabilities, nor any mention of proprietary expression platforms. They likely rely on external partners for protein expression."
                    },
                    {
                        "criterion": "Sufficient Funding",
                        "ok": True,
                        "why": "Kainova secured $32M CAD in Series B funding in February 2026, which is sufficient to support outsourcing to premium CDMOs like ExcellGene."
                    },
                    {
                        "criterion": "Service Focus",
                        "ok": True,
                        "why": "The company develops biologic drugs (monoclonal antibodies) for immuno-oncology and inflammation, which qualifies as a biotechnology focus."
                    },
                    {
                        "criterion": "Geographic Market Focus",
                        "ok": True,
                        "why": "Kainova is headquartered in Canada with operations in France and clinical activities in Europe and North America, both of which are ExcellGene priority regions."
                    },
                    {
                        "criterion": "Regulated markets",
                        "ok": True,
                        "why": "Kainova is running clinical trials in Europe and is headquartered in Canada, indicating intent to file in regulated markets (US, EU). There is no evidence of a domestic-only strategy."
                    }
                ]
            }
        ]
    },
    {
        "text": "Find European pharma companies developing biosimilars that may need a cell line development partner",
        "companies": [
            {
                "name": "Sandoz",
                "domain": "sandoz.com",
                "region": "Basel-Stadt",
                "country": "Switzerland",
                "geography": "Europe",
                "modalities": [
                    "Biosimilar",
                    "Small Molecule",
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)",
                    "Recombinant Protein / Peptide"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Sandoz is a global leader in biosimilars, with a large portfolio of monoclonal antibody biosimilars and recombinant proteins, all of which are produced using CHO expression platforms. Their activities directly align with ExcellGene’s core modalities."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and Sandoz develops biosimilars and biologics across a wide range of indications, including oncology, immunology, and infectious diseases. This makes them a fit regardless of specific therapeutic area."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Sandoz has a large number of commercialized and approved biosimilars and is actively launching new assets. Their ongoing development pipeline spans from preclinical to commercial stages."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Sandoz develops, manufactures, and commercializes therapeutic biologics (biosimilars and recombinant proteins), making them a direct fit for this filter."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Sandoz is not a CDMO or cell line development competitor; they are a biopharmaceutical company focused on developing and commercializing their own biosimilars and generics. They are a potential customer, not a competitor."
                    }
                ]
            },
            {
                "name": "Fresenius Kabi",
                "domain": "fresenius-kabi.com",
                "region": "Hesse",
                "country": "Germany",
                "geography": "Europe",
                "modalities": [
                    "Small Molecule",
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Antibody-Drug Conjugate (ADC)",
                    "Recombinant Protein / Peptide",
                    "Biosimilar",
                    "Medical Device"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Fresenius Kabi is a leading developer and manufacturer of biosimilars, monoclonal antibodies, and fusion proteins, with a global pipeline spanning these modalities. Their biosimilar and biopharma platforms rely on CHO-based cell line development, directly matching ExcellGene's targeting parameters."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "Fresenius Kabi operates across multiple therapeutic areas including oncology, autoimmune diseases, immunology, and hematology, all of which are relevant for CHO/HEK-expressed biologics. ExcellGene's platform is agnostic to indication, so all these areas qualify."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Fresenius Kabi has active biosimilar and biologics programmes in Phase 1, Phase 2, Phase 3, and commercial stages, with ongoing clinical trials and approved products. This aligns with ExcellGene's priority window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Fresenius Kabi is a global biopharmaceutical and pharmaceutical developer, manufacturing therapeutic biologics including biosimilars and monoclonal antibodies. This fits the target company type for ExcellGene."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Fresenius Kabi is not a CDMO or cell line development competitor; it is a biopharma company developing its own drugs and biosimilars. While they have manufacturing capabilities, they do not offer CDMO services as a primary business or proprietary cell line platforms competing with ExcellGene."
                    }
                ]
            },
            {
                "name": "Advanz Pharma",
                "domain": "advanzpharma.com",
                "region": "England",
                "country": "United Kingdom",
                "geography": "Europe",
                "modalities": [
                    "Biosimilar",
                    "Small Molecule"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Advanz Pharma is actively involved in the commercialization of biosimilars, including monoclonal antibodies such as canakinumab (Ilaris) and ofatumumab (Kesimpta), in partnership with Alvotech. These modalities directly align with ExcellGene's core platforms and clone library focus."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene serves all therapeutic areas where the drug is a CHO or HEK-expressed biologic. Advanz Pharma's focus on specialty, hospital, and rare disease medicines, including oncology and immunology, fits this broad inclusion criterion."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "The company is involved in late-stage clinical development (Phase 3) and has approved products, as evidenced by public clinical trial records and product listings. This matches ExcellGene's target window for CDMO engagement."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Advanz Pharma develops and commercializes therapeutic biologics, specifically biosimilars and monoclonal antibodies. It is not a diagnostics, device, or small-molecule-only company."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Advanz Pharma is not a CDMO, cell line provider, or proprietary expression platform vendor and does not compete with ExcellGene. Its business model centers on drug development and commercialization."
                    }
                ]
            },
            {
                "name": "mAbxience",
                "domain": "mabxience.com",
                "region": "Madrid",
                "country": "Spain",
                "geography": "Europe",
                "modalities": [
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Recombinant Protein / Peptide",
                    "Vaccines",
                    "Biosimilar"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "mAbxience develops and manufactures biosimilars, monoclonal antibodies, and fusion proteins using mammalian cell platforms, including CHO. Their CDMO service portfolio also includes bispecifics, aligning directly with ExcellGene's CHOExpress® and biosimilar targeting parameters."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and mAbxience’s pipeline covers oncology, women’s health, and respiratory diseases, all of which are relevant for CHO/HEK-expressed biologics. These areas are also high-probability indications for clone library matches."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "mAbxience has two biosimilars commercially available and at least six more in preclinical or clinical development, qualifying as an active biologics developer with contestable pipeline assets."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "mAbxience is a biopharmaceutical company focused on developing, manufacturing, and commercializing therapeutic biologics, including biosimilars and monoclonal antibodies. This fits ExcellGene’s customer profile."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "While mAbxience does offer CDMO services, its primary business is the development and commercialization of its own biosimilars and biologics, not competing as a general cell line provider or platform vendor. It is therefore a valid BD target, not a direct competitor."
                    }
                ]
            },
            {
                "name": "Formycon",
                "domain": "formycon.com",
                "region": "Bavaria",
                "country": "Germany",
                "geography": "Europe",
                "modalities": [
                    "Biosimilar",
                    "Monoclonal Antibody (mAb)",
                    "Bispecific Antibody",
                    "Recombinant Protein / Peptide"
                ],
                "fit": [
                    {
                        "criterion": "Modality Focus",
                        "ok": True,
                        "why": "Formycon develops biosimilars of monoclonal antibodies and recombinant proteins using CHO cell expression, directly matching the CHOExpress® platform. Their pipeline includes biosimilars for Lucentis (ranibizumab), Eylea (aflibercept), and pembrolizumab, all of which are CHO-expressed biologics and monoclonal antibodies."
                    },
                    {
                        "criterion": "Therapeutic Area Focus",
                        "ok": True,
                        "why": "ExcellGene is therapy-area agnostic, and Formycon's focus on ophthalmology, immunology, and immuno-oncology falls within the relevant spectrum for CHO-expressed biologics. There are no exclusionary therapeutic areas in their pipeline."
                    },
                    {
                        "criterion": "Development Stage",
                        "ok": True,
                        "why": "Formycon has biosimilars that are approved and marketed (FYB201, FYB203) and late-stage assets that have completed Phase 3 (FYB206/pembrolizumab). Their pipeline is actively advancing through late clinical and commercial stages."
                    },
                    {
                        "criterion": "Company Type",
                        "ok": True,
                        "why": "Formycon is a developer of therapeutic biologics, specifically biosimilars of monoclonal antibodies and related proteins. They do not primarily operate as a diagnostics, device, or small-molecule company."
                    },
                    {
                        "criterion": "Not a Competitor",
                        "ok": True,
                        "why": "Formycon is not a CDMO or cell line development competitor. They are a biosimilar product developer and do not offer CDMO or proprietary platform services to third parties."
                    }
                ]
            }
        ]
    }
]

# Steps 4 and 5: the decision makers of a few of those companies, from decision_makers.csv, grouped by function and then by
# seniority (only contacts that have both a name and a title). Every contact in the export is flagged as suggested for outreach.
# Emails and LinkedIn addresses are not in this file: the demo makes dummy ones up.
DECISION_MAKERS = [
    {
        "name": "Avenzo Therapeutics, Inc.",
        "domain": "avenzotx.com",
        "country": "United States",
        "total": 3,
        "groups": [
            {
                "function": "Operations / Manufacturing",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Ryan Bloomer",
                                "initials": "RB",
                                "title": "Senior Vice President CMC"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "General leadership",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T1",
                        "label": "C-Suite",
                        "contacts": [
                            {
                                "name": "Athena Countouriotis, M.D.",
                                "initials": "AC",
                                "title": "Co-Founder, President, Chief Executive Officer, Chairperson"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Other",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T3",
                        "label": "Director",
                        "contacts": [
                            {
                                "name": "Rafa",
                                "initials": "R",
                                "title": "Senior Director Clinical Trial Supplies"
                            }
                        ]
                    }
                ]
            }
        ],
        "modalities": [
            "Small Molecule",
            "Antibody-Drug Conjugate (ADC)"
        ]
    },
    {
        "name": "LigaChem Biosciences, Inc.",
        "domain": "ligachembio.com",
        "country": "South Korea",
        "total": 7,
        "groups": [
            {
                "function": "Scientific / R&D",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T4",
                        "label": "Manager & other",
                        "contacts": [
                            {
                                "name": "Philip Chung",
                                "initials": "PC",
                                "title": "Senior Research Scientist I"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "General leadership",
                "count": 4,
                "tiers": [
                    {
                        "tier": "T1",
                        "label": "C-Suite",
                        "contacts": [
                            {
                                "name": "Sejin Park, MBA",
                                "initials": "SP",
                                "title": "COO & CFO"
                            },
                            {
                                "name": "Jeiwook Chae, Ph.D.",
                                "initials": "JC",
                                "title": "CTO / CBO / CEO of ACB"
                            },
                            {
                                "name": "Young-Lag Cho, Ph.D.",
                                "initials": "YC",
                                "title": "Chief Development Officer"
                            },
                            {
                                "name": "Jinhwan Han, Ph.D.",
                                "initials": "JH",
                                "title": "Chief Technology Officer"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Other",
                "count": 2,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Chul-Woong Chung, Ph.D.",
                                "initials": "CC",
                                "title": "Head of the ADC Research Institute"
                            }
                        ]
                    },
                    {
                        "tier": "T4",
                        "label": "Manager & other",
                        "contacts": [
                            {
                                "name": "Morris Rosenberg, Ph.D.",
                                "initials": "MR",
                                "title": "ADC Manufacturing · CMC"
                            }
                        ]
                    }
                ]
            }
        ],
        "modalities": [
            "Antibody-Drug Conjugate (ADC)",
            "Small Molecule",
            "Vaccines"
        ]
    },
    {
        "name": "Zai Lab",
        "domain": "zailaboratory.com",
        "country": "China",
        "total": 5,
        "groups": [
            {
                "function": "Scientific / R&D",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T1",
                        "label": "C-Suite",
                        "contacts": [
                            {
                                "name": "Rafael Amado",
                                "initials": "RA",
                                "title": "President Research and Development"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Operations / Manufacturing",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "ZJ Li",
                                "initials": "ZL",
                                "title": "Senior Vice President, Head of CMC"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "General leadership",
                "count": 3,
                "tiers": [
                    {
                        "tier": "T1",
                        "label": "C-Suite",
                        "contacts": [
                            {
                                "name": "Andrew Zhu",
                                "initials": "AZ",
                                "title": "Chief Commercial Officer (CCO)"
                            },
                            {
                                "name": "James Yan",
                                "initials": "JY",
                                "title": "Chief Operating Officer, R&D"
                            },
                            {
                                "name": "Samantha Du, Ph.D.",
                                "initials": "SD",
                                "title": "Founder, Chairperson and Chief Executive Officer"
                            }
                        ]
                    }
                ]
            }
        ],
        "modalities": [
            "Small Molecule",
            "Monoclonal Antibody (mAb)",
            "Bispecific Antibody",
            "Antibody-Drug Conjugate (ADC)",
            "Recombinant Protein / Peptide",
            "Medical Device"
        ]
    },
    {
        "name": "ABL Bio",
        "domain": "ablbio.com",
        "country": "South Korea",
        "total": 4,
        "groups": [
            {
                "function": "Other",
                "count": 4,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Jaecheon Jerry Lee, MBA",
                                "initials": "JL",
                                "title": "Executive Vice President, Chief Financial Officer"
                            },
                            {
                                "name": "Sung-Ju Moon, Ph.D.",
                                "initials": "SM",
                                "title": "Executive Vice President, Chief Technology Officer"
                            },
                            {
                                "name": "Jungdae Kim, MBA",
                                "initials": "JK",
                                "title": "Executive Vice President, Chief Operations Officer"
                            },
                            {
                                "name": "Weon Kyoo You, Ph.D.",
                                "initials": "WY",
                                "title": "Executive Vice President, Chief Scientific Officer"
                            }
                        ]
                    }
                ]
            }
        ],
        "modalities": [
            "Bispecific Antibody",
            "Antibody-Drug Conjugate (ADC)"
        ]
    },
    {
        "name": "Diagonal Therapeutics",
        "domain": "diagonaltx.com",
        "country": "United States",
        "total": 6,
        "groups": [
            {
                "function": "Scientific / R&D",
                "count": 2,
                "tiers": [
                    {
                        "tier": "T1",
                        "label": "C-Suite",
                        "contacts": [
                            {
                                "name": "Patrick Andre",
                                "initials": "PA",
                                "title": "Chief Scientific Officer"
                            }
                        ]
                    },
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Melissa Geddie",
                                "initials": "MG",
                                "title": "VP, Drug Discovery, Diagonal Therapeutics"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Operations / Manufacturing",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Benjamin Hutchins",
                                "initials": "BH",
                                "title": "Vice President, CMC"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Finance / Legal",
                "count": 1,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Eric Duhaime",
                                "initials": "ED",
                                "title": "SVP, Finance & Corporate Development"
                            }
                        ]
                    }
                ]
            },
            {
                "function": "Other",
                "count": 2,
                "tiers": [
                    {
                        "tier": "T2",
                        "label": "VP / Head",
                        "contacts": [
                            {
                                "name": "Pamela Meneses",
                                "initials": "PM",
                                "title": "VP Controller"
                            }
                        ]
                    },
                    {
                        "tier": "T4",
                        "label": "Manager & other",
                        "contacts": [
                            {
                                "name": "Juan Fiallo",
                                "initials": "JF",
                                "title": "Senior Associate Scientist"
                            }
                        ]
                    }
                ]
            }
        ],
        "modalities": [
            "Bispecific Antibody",
            "Monoclonal Antibody (mAb)"
        ]
    }
]
