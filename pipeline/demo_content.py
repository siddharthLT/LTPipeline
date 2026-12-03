"""The guided BioLens demo: one entry per sidebar segment.

Each segment's `steps` are the subtasks listed on the right; choosing one shows that step in the demo view, and its
`ctas` entry (optional) is the button under that step's screen that takes you to the next step.
To give a segment a real screen, add pipeline/templates/pipeline/demo/<slug>.html (it fills the demo view; mark each
step's screen with data-step-panel="<n>" and the page shows the one that is chosen).
"""

CUSTOMER = 'Excellgene'  # the company the demo is for; named in the step 2 heading and the bar at the bottom
BIOLENS_URL = 'https://app.lunartree.bio'

SEGMENTS = [
    {
        'slug': 'finding-opportunities', 'title': 'Finding opportunities',
        'summary': 'Five steps, and how BioLens enables each one.',
        'steps': [
            'Find and evaluate companies that fit your modality, therapeutic focus and geography',
            'Find more companies like the ones that are a good fit for you',
            'Assess why a company is a good fit for you, and why now',
            'Find decision makers and connections within the company',
            'Copilot drafts the brief, and the outreach you need to do, grounded in real signals',
        ],
        # the button under each step's screen, which takes you to the next step (None: no button yet)
        'ctas': ['Show me more companies like this', 'Tell me why these companies fit', 'Find the decision makers', 'Draft outreach', None],
    },
    {
        'slug': 'deal-intelligence', 'title': 'Deal intelligence',
        'summary': 'How BioLens helps you research across sources, so you stay on top of what is changing across your market.',
        'steps': [
            'Get key signals of what is happening at key accounts across funding, hiring, filings and trial stages',
            'The deal assistant acts as your analyst: it finds what is important, builds briefs and clarifies your questions',
            'Your Monday morning brief and weekly wraps compile new pipeline, existing key accounts, and an account worth a deep dive',
        ],
        'ctas': ['Give me a brief', 'Show me my Monday brief', None],
    },
    {
        'slug': 'molecule-and-program-intelligence', 'title': 'Molecule and program intelligence',
        'summary': 'How BioLens helps you identify and evaluate a high-demand molecule, and find the companies working on it.',
        'steps': [
            'Evaluate a molecule for BD or R&D fit',
            'Find the companies working on it, when the patent expires, its regulatory status and market availability',
        ],
        'ctas': ['Show Details', None],
    },
    {
        'slug': 'conference-prep', 'title': 'Conference prep',
        'summary': 'How BioLens helps you prepare for conferences.',
        'steps': [
            'Track the conferences and trade shows relevant to your team, through a calendar',
            'See which companies are sponsoring, presenting or attending',
            'Copilot drafts the brief and what you need to prepare before you meet in person',
        ],
        'ctas': ['Show me who is attending', 'Prepare my meeting brief', None],
    },
    {
        'slug': 'crm-sync-and-integrations', 'title': 'CRM sync and integrations',
        'summary': 'Keep your accounts updated on your existing keeper surfaces, with BioLens and your internal sources.',
        'steps': [
            'Track existing opportunities across territories, your service segments, conferences and internal sources such as emails and databases',
            'Evaluate and sync new high and medium fit opportunities to your CRM',
        ],
    },
    {
        'slug': 'rfp-build-and-tracking', 'title': 'RFP build and tracking',
        'summary': 'Track inbound opportunities, evaluate RFP requirements and keep your entire bid cycle in one place.',
        'steps': [
            'The lead intelligence agent tracks inbound opportunities',
            'It drafts the RFP and builds the bid decision memo',
            'It routes questions to the person responsible',
            'After submission, it tracks responses from sponsors',
        ],
        'ctas': ['Draft the RFP', 'Route the questions', 'Track the sponsor responses', None],
    },
    {
        'slug': 'leadership-insights', 'title': 'Leadership insights and deal assessment',
        'summary': 'How BioLens tells leadership what is happening across the market, and how the organisation is reacting to it.',
        'steps': [
            'Ask what kind of trends you would want to see in your market',
            'Or ask how your team acted on new opportunities last quarter, month on month',
            'Get dashboards set up so your team has visibility, and share them with teammates',
        ],
        'ctas': ['Show me how my team is doing', 'Build me a dashboard', None],
    },
]

# Phase 1 is what is live today; Phase 2 is scoped with the Excellgene team after the contract is signed.
for _i, _s in enumerate(SEGMENTS):
    _s['phase'] = 1 if _i < 4 else 2

BY_SLUG = {s['slug']: s for s in SEGMENTS}
