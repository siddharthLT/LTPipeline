"""Segment 3 (Molecule and program intelligence): the molecules in the Excellgene biosimilars workspace (step 1) and the profile of each (step 2).
Abatacept is as the product shows it. The others follow the same fields and are written from the public product labels, so check them
before showing anyone who knows the molecule well. The source chips are the kinds of sites the product cites, not live links."""

MOLECULES = [
    {
        'name': 'abatacept', 'status': 'Feasibility Established', 'status_kind': 'feasible', 'score': '9.0', 'decision': 'Go', 'advance': 'Advance',
        'product_name': 'abatacept', 'product_type': 'Biologic (Recombinant Fusion Protein)',
        'area': 'Rheumatology (Rheumatoid Arthritis, Psoriatic Arthritis, Juvenile Idiopathic Arthritis, aGVHD Prophylaxis)',
        'profile': [
            ('Dosage Form', 'Lyophilized Powder for IV Infusion; Solution for Subcutaneous Injection (Prefilled Syringe/Autoinjector)',
             'Marketed as 250 mg lyophilized IV, and 50, 87.5, 125 mg/mL SC solutions in prefilled syringes/autoinjectors.', ['accessdata.fda.gov', 'drugs.com']),
            ('Manufacturer', 'Bristol-Myers Squibb (innovator, Orencia); Dr. Reddy’s Laboratories (biosimilar, India, filing US/EU); Gland Pharma (supply partner, India); Kashiv Biosciences (pipeline, US/EU); Mylan (Momenta Pharma, early development)',
             'BMS is the global innovator; Dr Reddy’s manufactures (biosimilar) in India and is lead global challenger filing with FDA/EMA; Gland Pharma supplies Dr Reddy’s; Kashiv and Mylan/Momenta in biosimilar pipeline.',
             ['ema.europa.eu', 'pharma.economictimes.indiatimes.com', 'pearceip.law', 'centerforbiosimilars.com']),
            ('Development Stage', 'Approved', 'Approved by FDA (2005) and EMA (2007); authorized globally for multiple indications.', ['ema.europa.eu', 'accessdata.fda.gov']),
            ('Regulatory Status', 'Globally Approved: FDA (US), EMA (EU), CDSCO (India); pending biosimilar approvals (US/EU)',
             'Bristol-Myers Squibb (innovator) authorized in US, EU, Japan, India, etc. Dr. Reddy’s biosimilar approved in India (2026), FDA/EMA review pending.', ['ema.europa.eu', 'pharma.economictimes.indiatimes.com']),
            ('Target Population', 'Adults with moderate-to-severe rheumatoid arthritis or psoriatic arthritis; pediatric patients (≥2 years) with polyarticular JIA or aGVHD prophylaxis',
             'Labeled: adults (RA, PsA, aGVHD) and children ≥2 years (JIA, PsA, aGVHD), per EMA/FDA label and clinical guidelines.', ['ema.europa.eu', 'drugs.com']),
        ],
    },
    {
        'name': 'adalimumab', 'status': 'Feasibility Established', 'status_kind': 'feasible', 'score': '9.0', 'decision': 'Go', 'advance': 'Advance',
        'product_name': 'adalimumab', 'product_type': 'Formulation (Biologic Monoclonal Antibody)',
        'area': 'Immunology (Rheumatoid Arthritis, Psoriasis, Crohn’s Disease, Ulcerative Colitis, Uveitis)',
        'profile': [
            ('Dosage Form', 'Solution for Subcutaneous Injection (Prefilled Pen or Syringe)', 'Marketed in single-dose prefilled pens and syringes, including a 100 mg/mL citrate-free formulation.', ['accessdata.fda.gov', 'drugs.com']),
            ('Manufacturer', 'AbbVie (innovator, Humira); biosimilars from Amgen (Amjevita), Sandoz (Hyrimoz), Samsung Bioepis (Hadlima), Boehringer Ingelheim (Cyltezo)',
             'AbbVie is the global innovator; several biosimilars are marketed in the US and EU, with more interchangeable versions approved.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Development Stage', 'Approved', 'Approved by FDA (2002) and EMA (2003); authorized globally for multiple indications.', ['ema.europa.eu', 'accessdata.fda.gov']),
            ('Regulatory Status', 'Globally Approved: FDA (US), EMA (EU); multiple biosimilars approved (US/EU)', 'Biosimilar competition has been established in Europe since 2018 and in the US since 2023.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Target Population', 'Adults with rheumatoid arthritis, psoriatic arthritis, ankylosing spondylitis, Crohn’s disease, ulcerative colitis, plaque psoriasis, hidradenitis suppurativa or uveitis; pediatric patients with JIA, Crohn’s disease, ulcerative colitis, hidradenitis suppurativa or uveitis',
             'Labeled for adults and, for selected indications, children, per EMA/FDA label.', ['ema.europa.eu', 'drugs.com']),
        ],
    },
    {
        'name': 'aflibercept', 'status': 'Feasibility Established', 'status_kind': 'feasible', 'score': '9.0', 'decision': 'Go', 'advance': 'Advance',
        'product_name': 'aflibercept', 'product_type': 'Biologic (Recombinant Fusion Protein)',
        'area': 'Ophthalmology (Wet AMD, Diabetic Macular Edema, Diabetic Retinopathy, Retinal Vein Occlusion)',
        'profile': [
            ('Dosage Form', 'Solution for Intravitreal Injection (Vial or Prefilled Syringe)', 'Marketed as 2 mg (40 mg/mL) and 8 mg high-dose presentations for injection into the eye.', ['accessdata.fda.gov', 'drugs.com']),
            ('Manufacturer', 'Regeneron (US innovator, Eylea); Bayer (ex-US); biosimilars from Amgen (Pavblu), Sandoz (Enzeevu), Celltrion (Eydenzelt), Samsung Bioepis (Opuviz), Formycon (Ahzantive)',
             'Regeneron and Bayer share the innovator rights; biosimilar launches depend on patent litigation outcomes.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Development Stage', 'Approved', 'Approved by FDA (2011) and EMA (2012); authorized globally for multiple retinal indications.', ['ema.europa.eu', 'accessdata.fda.gov']),
            ('Regulatory Status', 'Globally Approved: FDA (US), EMA (EU); biosimilars approved (US/EU)', 'Several biosimilars have been approved; US launches have been shaped by patent litigation.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Target Population', 'Adults with neovascular (wet) age-related macular degeneration, diabetic macular edema, diabetic retinopathy and macular edema after retinal vein occlusion',
             'Labeled for adults, per EMA/FDA label; retinopathy of prematurity is covered in some regions.', ['ema.europa.eu', 'drugs.com']),
        ],
    },
    {
        'name': 'bevacizumab', 'status': 'Feasibility Established', 'status_kind': 'feasible', 'score': '9.0', 'decision': 'Go', 'advance': 'Advance',
        'product_name': 'bevacizumab', 'product_type': 'Biologic (Monoclonal Antibody)',
        'area': 'Oncology (Colorectal, Lung, Glioblastoma, Renal, Cervical, Ovarian Cancer)',
        'profile': [
            ('Dosage Form', 'Solution for Intravenous Infusion (Single-Dose Vials)', 'Marketed as 100 mg/4 mL and 400 mg/16 mL vials.', ['accessdata.fda.gov', 'drugs.com']),
            ('Manufacturer', 'Genentech/Roche (innovator, Avastin); biosimilars from Amgen (Mvasi), Pfizer (Zirabev), Amneal (Alymsys), Celltrion (Vegzelma)',
             'Roche is the global innovator; biosimilars are established in the US and EU.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Development Stage', 'Approved', 'Approved by FDA (2004) and EMA (2005); authorized globally for multiple cancers.', ['ema.europa.eu', 'accessdata.fda.gov']),
            ('Regulatory Status', 'Globally Approved: FDA (US), EMA (EU); multiple biosimilars approved (US/EU)', 'Biosimilars have been on the market in Europe since 2017 and in the US since 2019.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Target Population', 'Adults with metastatic colorectal cancer, non-small cell lung cancer, glioblastoma, renal cell carcinoma, cervical cancer or ovarian cancer',
             'Labeled for adults, per EMA/FDA label and clinical guidelines.', ['ema.europa.eu', 'drugs.com']),
        ],
    },
    {
        'name': 'daratumumab', 'status': 'In Development', 'status_kind': 'dev', 'score': '9.0', 'decision': 'Go', 'advance': 'Advance',
        'product_name': 'daratumumab', 'product_type': 'Formulation (Monoclonal Antibody)',
        'area': 'Oncology (Multiple Myeloma, AL Amyloidosis)',
        'profile': [
            ('Dosage Form', 'Solution for Intravenous Infusion; Subcutaneous Injection co-formulated with hyaluronidase', 'Marketed as Darzalex (IV) and Darzalex Faspro (subcutaneous).', ['accessdata.fda.gov', 'drugs.com']),
            ('Manufacturer', 'Janssen, a Johnson & Johnson company (innovator, Darzalex); Genmab (license partner)', 'Janssen holds the commercial rights; no biosimilar has been approved yet.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Development Stage', 'Approved (innovator); biosimilars in development', 'Darzalex approved by FDA (2015) and EMA (2016); the subcutaneous form followed in 2020.', ['ema.europa.eu', 'accessdata.fda.gov']),
            ('Regulatory Status', 'Globally Approved: FDA (US), EMA (EU); no biosimilar approved yet', 'Biosimilar developers are still at an early stage.', ['ema.europa.eu', 'centerforbiosimilars.com']),
            ('Target Population', 'Adults with newly diagnosed or relapsed/refractory multiple myeloma; adults with light chain (AL) amyloidosis (subcutaneous form)', 'Labeled for adults, per EMA/FDA label.', ['ema.europa.eu', 'drugs.com']),
        ],
    },
]
