"""The guide: for each use case, why it exists, what it does, what it solves, and for each step what you do, what BioLens does and what you get.
The screens in each walkthrough are the interactive demo screens (pipeline/templates/pipeline/demo/<slug>/<n>.html); this file is the explanation around them."""

INTRO = {
    'title': 'How BioLens works for Excellgene',
    'lede': 'Seven use cases, from finding the right companies to reporting to leadership. Each one is explained the same way: why it exists, what it does and what it solves, then a walkthrough you can click through.',
    'read': [
        ('Purpose', 'Why this use case exists and who it is for.'),
        ('What it does', 'The few things BioLens does for you.'),
        ('What it solves', 'The problem today, and what changes.'),
        ('Walkthrough', 'Each step: what you do, what BioLens does, and what you get, next to a screen you can use.'),
    ],
    'phases': {1: ('Phase 1', 'Live today'), 2: ('Phase 2', 'To scope with the Excellgene team after the contract')},
}

GUIDE = {
    'finding-opportunities': {
        'purpose': 'Find the companies most likely to need Excellgene’s services, and start the conversation, without building lists by hand.',
        'does': ['Searches the market in plain language', 'Scores every company against Excellgene’s fit criteria, and explains each score', 'Finds the right decision makers and drafts outreach for each'],
        'before': 'Business development spends days building lists from conferences, databases and LinkedIn, and still cannot tell which companies are a real fit.',
        'after': 'A ranked, explained list of target companies, the right contacts at each, and a first email ready to review.',
        'outcome': 'You go from a market of thousands to a short list you can act on, with the reason behind every name.',
        'steps': [
            {'title': 'Review the companies', 'do': 'Open the list of companies matched to Excellgene’s profile. Filter by geography, modality or fit.', 'does': 'Pulls companies from the LunarTree data and shows stage, modality, funding and location, with a fit ring on each.', 'get': 'A working shortlist instead of a blank spreadsheet.'},
            {'title': 'Ask for more like these', 'do': 'Type a request, or pick a suggested one, such as “Show me more companies like this”.', 'does': 'Turns the request into filters and returns a refined list of similar companies.', 'get': 'New targets without learning a query language.'},
            {'title': 'See why each company fits', 'do': 'Ask why these companies fit, and open any company.', 'does': 'Checks each company against Excellgene’s criteria (modality, therapeutic area, stage, company type, not a competitor, funding) and explains each result in a sentence.', 'get': 'Confidence to prioritise, and a reason you can give your team.'},
            {'title': 'Find the decision makers', 'do': 'Open a company to see its contacts, grouped by function.', 'does': 'Surfaces the people who matter for manufacturing, regulatory and R&D decisions, with email and LinkedIn.', 'get': 'Who to talk to, not just which company.'},
            {'title': 'Draft outreach', 'do': 'Choose a person and write outreach. Review the draft and send it.', 'does': 'Drafts an email shaped by the person’s role and the company’s modalities, so no two emails read the same.', 'get': 'A first email ready to review and send, in seconds.'},
        ],
    },
    'deal-intelligence': {
        'purpose': 'Tell the team what has changed at the accounts they care about, so they reach out at the right moment.',
        'does': ['Watches news, trials, funding and hiring for each account', 'Explains why each signal matters to Excellgene', 'Writes an account brief on request, and a weekly digest by email'],
        'before': 'Signals are scattered across news sites, filings and trial registries, so the team finds out late, or not at all.',
        'after': 'Signals arrive already explained, with a brief for any account and a Monday email that says where to look first.',
        'outcome': 'The team starts each week knowing which accounts moved and why, instead of searching for it.',
        'steps': [
            {'title': 'See the latest signals', 'do': 'Pick an account to see what has happened there recently.', 'does': 'Collects funding, clinical, people and event signals from news and registries, and adds a line on why each one matters.', 'get': 'The recent history of an account on one screen.'},
            {'title': 'Ask Copilot for a brief', 'do': 'Choose “Give me a brief” for the account.', 'does': 'Copilot reads the signals, checks stage and funding, scores fit, finds who to contact, and writes a short brief you can download.', 'get': 'A one-page account brief in under a minute.'},
            {'title': 'Get it in your inbox', 'do': 'Open the emails BioLens sends: the Monday brief, the new pipeline digest, an account deep dive and the newsletter.', 'does': 'Builds each email from the same signals, accounts and contacts, and sends it on a schedule.', 'get': 'The week’s priorities delivered, without opening the app.'},
        ],
    },
    'molecule-and-program-intelligence': {
        'purpose': 'Judge a molecule or program for fit with Excellgene: where it stands, who makes it, and whether it is worth pursuing.',
        'does': ['Lists molecules with their status, score and decision', 'Scores the opportunity and how closely it matches a clone', 'Profiles dosage form, manufacturer, stage, regulatory status and target population, with sources'],
        'before': 'The facts about a molecule sit in labels, regulator sites and news, and someone assembles them by hand for every review.',
        'after': 'One profile per molecule, with a score and a source behind every fact.',
        'outcome': 'A BD or R&D review that used to take an afternoon takes a few minutes, and every claim can be traced.',
        'steps': [
            {'title': 'Pick the molecules', 'do': 'Tick the molecules you want to compare, or open one. Choose Show Details.', 'does': 'Lists biosimilar and novel molecules with status, overall fit, score, decision and clone match.', 'get': 'A side-by-side view of which molecules are worth a closer look.'},
            {'title': 'Read the profile', 'do': 'Move between the molecules you picked. Open and close the product profile.', 'does': 'Builds a profile with an opportunity score and the key facts, each with the sources it came from.', 'get': 'A traceable profile you can share with the team.'},
        ],
    },
    'conference-prep': {
        'purpose': 'Make every conference meeting count by knowing who will be there, and what to say, before you travel.',
        'does': ['Tracks the conferences that matter on one calendar', 'Shows which of your target companies are exhibiting, speaking or attending', 'Writes a meeting prep brief for each company'],
        'before': 'Teams arrive at a conference with an attendee list and no plan, and meetings depend on who remembers what.',
        'after': 'A prioritised list of companies to meet, and a one-page brief for each meeting.',
        'outcome': 'Every meeting has a goal, the right contact and current news to open with.',
        'steps': [
            {'title': 'Track the conferences', 'do': 'Look across the year and choose a conference.', 'does': 'Keeps a calendar of the conferences and trade shows relevant to your team.', 'get': 'One view of where you need to be, and when.'},
            {'title': 'See who is going', 'do': 'Switch between conferences and choose a company.', 'does': 'Matches your target companies to each conference and shows their role there, fit and contacts.', 'get': 'A short list of who to meet at each event.'},
            {'title': 'Prepare the meeting', 'do': 'Choose Prepare. Read the brief and download it.', 'does': 'Copilot writes the brief: goal for the meeting, why meet them, who to meet, recent signals, questions to ask and a checklist.', 'get': 'A meeting brief ready before you leave.'},
        ],
    },
    'crm-sync-and-integrations': {
        'purpose': 'Keep the CRM current without double entry, so what BioLens finds and what the team sees match.',
        'does': ['Pushes reviewed accounts to your CRM (Salesforce, Dynamics 365, HubSpot, Zoho)', 'Monitors the accounts already there and keeps them up to date', 'Lets the team edit stage, owner and next step in place'],
        'before': 'People copy account details into the CRM by hand, so it goes stale and nobody trusts it.',
        'after': 'Accounts land in the CRM with an owner and a stage, and stay current as things change.',
        'outcome': 'The CRM becomes a place the team can rely on, with no copying between tools.',
        'steps': [
            {'title': 'Review and push an account', 'do': 'Read the reason an account is a priority, then add it to the CRM.', 'does': 'Shows the accounts worth adding with the reasons, and writes the one you pick to the CRM.', 'get': 'A new account in the CRM in one click.'},
            {'title': 'See it in the CRM', 'do': 'Look at the new account. Filter by stage, open its details and edit them.', 'does': 'Adds the account as New with an owner and the Qualified stage, and a keeper keeps watching the accounts for changes.', 'get': 'A CRM that updates itself, and that you can still edit.'},
        ],
    },
    'rfp-build-and-tracking': {
        'purpose': 'Respond to RFPs faster and more consistently, with the right people answering the right parts.',
        'does': ['Tracks inbound opportunities and the RFP that arrives', 'Drafts the requirements matrix, answers from approved content and the bid decision memo', 'Routes each open question or decision to the person responsible', 'Tracks sponsor responses after submission and syncs them to the CRM'],
        'before': 'RFPs arrive as long PDFs, answers are chased by email, and the CRM lags behind what is actually happening.',
        'after': 'One workspace from intake to award, with every question owned and every update in the CRM.',
        'outcome': 'The bid team spends its time on decisions, not on chasing and copying.',
        'steps': [
            {'title': 'Track the opportunity', 'do': 'Open the opportunity record for the RFP that arrived.', 'does': 'Holds the sponsor, owner, due date, why it entered and the link to the CRM.', 'get': 'Everything about the bid in one place.'},
            {'title': 'Draft the RFP and the bid memo', 'do': 'Ask Copilot to draft the response. Filter and open requirements, then read the memo.', 'does': 'Reads the RFP, extracts the requirements, drafts answers from approved content with citations, and writes the bid decision memo.', 'get': 'A first draft and a clear recommendation to bid or not.'},
            {'title': 'Route questions to people', 'do': 'Watch each open question and decision go to its owner. Open any item.', 'does': 'Assigns each item to the right expert or decision maker, with a due date, and notifies them.', 'get': 'No question left without an owner.'},
            {'title': 'Track sponsor responses', 'do': 'After submission, review the sponsor’s questions. Mark them answered.', 'does': 'Tracks each clarification and scope change with its owner and date, and writes every change back to the CRM.', 'get': 'A current view of the bid, in the CRM too.'},
        ],
    },
    'leadership-insights': {
        'purpose': 'Give leadership a clear view of the market, and of how the team is acting on it.',
        'does': ['Answers questions by reading across several databases', 'Shows leads, fit, regions and what each team member has done', 'Builds a dashboard you can share with teammates'],
        'before': 'Leaders wait for reports to be assembled, and team activity lives in separate spreadsheets.',
        'after': 'Ask a question, get the data, and share a dashboard the whole team can see.',
        'outcome': 'Leadership sees market shifts and team activity in the same place, whenever they ask.',
        'steps': [
            {'title': 'Ask about the market', 'do': 'Ask a question about your market, such as which accounts started new trials.', 'does': 'Copilot reads the trial registries and company news, matches them to your accounts, and shows a table and a chart.', 'get': 'An answer with the data behind it.'},
            {'title': 'See how the team is acting', 'do': 'Ask how the team acted on new leads last quarter.', 'does': 'Reads leads, CRM actions and email, and shows how many leads came in, how many were high, medium or low fit, who actioned them and from which regions.', 'get': 'A clear picture of activity by person, region and month.'},
            {'title': 'Share a dashboard', 'do': 'Open the dashboard, export it, or share it with teammates.', 'does': 'Combines the views into one dashboard and sends a link to the people you choose, with view or edit access.', 'get': 'One shared source of truth for the team.'},
        ],
    },
}
