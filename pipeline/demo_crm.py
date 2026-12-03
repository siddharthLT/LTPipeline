"""Segment 5 (CRM sync): the accounts BioLens suggests pushing to the CRM (step 1) and the Excellgene CRM they land in (step 2).
The three accounts and their one-line reasons follow the product screenshot; the other CRM rows, owners, stages and contacts are illustrative sample data."""

STAGES = ['Qualified', 'Discovery', 'Proposal', 'Negotiation']

NEW_ACCOUNTS = [
    {'name': 'AbCellera Biologics Inc.', 'flag': '\U0001F1E8\U0001F1E6', 'hq': 'British Columbia, Canada', 'founded': '2012', 'employees': '561', 'domain': 'abcellera.com',
     'why': 'High-priority BD target: $200M public offering, strong Phase 2 results, and an active manufacturing vendor evaluation window.'},
    {'name': 'Biohaven, Ltd.', 'flag': '\U0001F1FA\U0001F1F8', 'hq': 'New Haven, Connecticut', 'founded': '2022', 'employees': '274', 'domain': 'biohaven.com',
     'why': 'High-priority BD target: $400M non-dilutive funding from SK Biopharmaceuticals and a pivotal-stage biologics pipeline.'},
    {'name': 'Apogee Therapeutics', 'flag': '\U0001F1FA\U0001F1F8', 'hq': 'Waltham, Massachusetts', 'founded': '2022', 'employees': '', 'domain': 'apogeetherapeutics.com',
     'why': 'High-priority BD target: Phase 2 mAb pipeline with strong modality fit and no disclosed manufacturing partner.'},
]

EXISTING = [
    {'name': 'MoonLake Immunotherapeutics', 'owner': 'Uday Ulhe', 'stage': 'Negotiation', 'hq': 'Zug, Switzerland'},
    {'name': 'Cullinan Therapeutics', 'owner': 'Joeri Kint', 'stage': 'Proposal', 'hq': 'Cambridge, Massachusetts'},
    {'name': 'Sutro Biopharma', 'owner': 'Joeri Kint', 'stage': 'Discovery', 'hq': 'South San Francisco, California'},
    {'name': 'Vir Biotechnology', 'owner': 'Katie Kilgour', 'stage': 'Qualified', 'hq': 'San Francisco, California'},
    {'name': 'Adagene', 'owner': 'Katie Kilgour', 'stage': 'Discovery', 'hq': 'San Diego, California'},
]

CONTACTS = [
    {'name': 'Jordan Lee', 'title': 'VP, Technical Operations', 'email': 'jordan.lee@example.com'},
    {'name': 'Sam Rivera', 'title': 'Head of CMC', 'email': 'sam.rivera@example.com'},
    {'name': 'Priya Shah', 'title': 'Director, Business Development', 'email': 'priya.shah@example.com'},
]

# The tools the CRM keeper works with. Logos come from each tool's own site favicon.
LOGOS = [
    {'name': 'Dynamics 365', 'domain': 'dynamics.microsoft.com'},
    {'name': 'Salesforce', 'domain': 'salesforce.com'},
    {'name': 'Zoho CRM', 'domain': 'zoho.com'},
    {'name': 'HubSpot', 'domain': 'hubspot.com'},
    {'name': 'Apollo', 'domain': 'apollo.io'},
    {'name': 'Gmail', 'domain': 'gmail.com'},
]
