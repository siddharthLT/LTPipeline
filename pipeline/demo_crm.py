"""CRM sync: accounts and contacts.
Every company, person, molecule, figure and news item here is made up: the demo is public."""

STAGES = ['Qualified', 'Discovery', 'Proposal', 'Negotiation']

NEW_ACCOUNTS = [{'name': 'Amberly Biologics Inc.',
  'flag': '🇨🇦',
  'hq': 'British Columbia, Canada',
  'founded': '2015',
  'employees': '320',
  'domain': 'amberly.example.com',
  'why': 'High-priority BD target: a recent public offering, Phase 2 results and an open manufacturing evaluation window.'},
 {'name': 'Fernway Therapeutics',
  'flag': '🇺🇸',
  'hq': 'New Haven, Connecticut',
  'founded': '2020',
  'employees': '180',
  'domain': 'fernway.example.com',
  'why': 'High-priority BD target: new non-dilutive funding and a pivotal-stage biologics pipeline.'},
 {'name': 'Gresham Bio, Ltd.',
  'flag': '🇺🇸',
  'hq': 'Waltham, Massachusetts',
  'founded': '2021',
  'employees': '',
  'domain': 'gresham.example.com',
  'why': 'High-priority BD target: Phase 2 antibody pipeline with strong modality fit and no disclosed manufacturing partner.'}]

EXISTING = [{'name': 'Elmstead Immunotherapeutics', 'owner': 'Alex Morgan', 'stage': 'Negotiation', 'hq': 'Zug, Switzerland'},
 {'name': 'Kirrin Therapeutics', 'owner': 'Daniel Brooks', 'stage': 'Proposal', 'hq': 'Cambridge, Massachusetts'},
 {'name': 'Calloway Biopharma', 'owner': 'Daniel Brooks', 'stage': 'Discovery', 'hq': 'South San Francisco, California'},
 {'name': 'Thorne Biotechnology', 'owner': 'Nina Patel', 'stage': 'Qualified', 'hq': 'San Francisco, California'},
 {'name': 'Pellvane Bio', 'owner': 'Nina Patel', 'stage': 'Discovery', 'hq': 'San Diego, California'}]

CONTACTS = [{'name': 'Jordan Lee', 'title': 'VP, Technical Operations', 'email': 'jordan.lee@example.com'},
 {'name': 'Sam Rivera', 'title': 'Head of CMC', 'email': 'sam.rivera@example.com'},
 {'name': 'Priya Shah', 'title': 'Director, Business Development', 'email': 'priya.shah@example.com'}]

LOGOS = [{'name': 'Dynamics 365', 'domain': 'dynamics.microsoft.com'},
 {'name': 'Salesforce', 'domain': 'salesforce.com'},
 {'name': 'Zoho CRM', 'domain': 'zoho.com'},
 {'name': 'HubSpot', 'domain': 'hubspot.com'},
 {'name': 'Apollo', 'domain': 'apollo.io'},
 {'name': 'Gmail', 'domain': 'gmail.com'}]
