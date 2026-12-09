"""The guide: for each use case, why it exists, what it does, what it solves, and for each step what this normally takes and what the AI coworker already does.
The screens in each walkthrough are the interactive demo screens (pipeline/templates/pipeline/demo/<slug>/<n>.html); this file is the explanation around them."""

INTRO = {'title': 'BioLens – AI Coworkers that simplify CDMO BD',
 'lede': 'From finding new opportunities and knowing your Monday brief to acting on accounts that matter and keeping '
         'your CRM synced. BioLens agents work through your market and help you stay on top of everything that moves. '
         'Here’s how.',
 'phases': {1: ('Phase 1', 'What goes live in 24 hours'), 2: ('Phase 2', 'What goes live in 30 days')}}

GUIDE = {'finding-opportunities': {'purpose': 'Find the companies most likely to need your services, and start the '
                                      'conversation, without building lists by hand.',
                           'does': ['Searches the market in plain language',
                                    'Scores every company against your fit criteria, and explains each score',
                                    'Finds the right decision makers and drafts outreach for each'],
                           'before': 'Business development spends days building lists from conferences, databases and '
                                     'LinkedIn, and still cannot tell which companies are a real fit.',
                           'after': 'A ranked, explained list of target companies, the right contacts at each, and a '
                                    'first email ready to review.',
                           'outcome': 'You go from a market of thousands to a short list you can act on, with the '
                                      'reason behind every name.',
                           'steps': [{'text_guide': 'Building this list by hand means days in pharma databases and '
                                                    'spreadsheets. Our Copilot has already scanned the market and '
                                                    'lined up the companies that match your modality, focus '
                                                    'and geography.',
                                      'marks': [{'sel': '[data-dt-row][data-fit="strong"] .dt__fit svg',
                                                 'msg': 'BioLens found you a high opportunity fit, check it out',
                                                 'delay': 1800},
                                                {'sel': '.dt__detail:not([hidden]) .dt__assess',
                                                 'msg': 'BioLens tells you why this company is a good fit',
                                                 'delay': 3200}]},
                                     {'text_guide': 'Finding lookalikes usually means rerunning searches across '
                                                    'several tools. Our Copilot takes the companies you like and finds '
                                                    'more that fit in the same way.',
                                      'marks': [{'sel': '.ws__box',
                                                 'msg': 'Find more companies like the ones that matter to you here',
                                                 'delay': 1800},
                                                {'sel': '[data-ws-result]:not([hidden]) [data-sf-col]',
                                                 'msg': 'BioLens tells you why this company fits you and how alike it '
                                                        'is to the kind of companies you are looking for',
                                                 'delay': 2500}]},
                                     {'text_guide': 'Judging fit is hours of reading pipelines, funding and news for '
                                                    'each company. Our Copilot has already checked each one against '
                                                    'your criteria and tells you why it fits, and why now.',
                                      'marks': [{'sel': '[data-ft-panel]:not([hidden]) .dt__qs',
                                                 'msg': 'BioLens matches fit based on the criteria you define',
                                                 'delay': 1800},
                                                {'sel': '[data-ft-panel]:not([hidden]) .dt__qs li',
                                                 'from': 5,
                                                 'msg': 'You define which criteria make a high opportunity',
                                                 'delay': 2200}]},
                                     {'text_guide': 'Scanning LinkedIn and contact lists for the right people can take '
                                                    'hours. Our Copilot already does it and tells you who the decision '
                                                    'maker is, and which of them are connected to your contacts.',
                                      'marks': [{'sel': '.dc__list', 'at': 'tl',
                                                 'after': '[data-dc-opts]',
                                                 'msg': 'BioLens found these decision makers for you',
                                                 'delay': 1500},
                                                {'sel': '[data-dc-opts]', 'at': 'tl',
                                                 'after': '[data-dc-opts]',
                                                 'msg': 'BioLens found their contact options',
                                                 'delay': 2000},
                                                {'sel': '[data-dc-warm]', 'at': 'r',
                                                 'after': '[data-dc-warm]',
                                                 'msg': 'BioLens tells you who in your org knows this person, so you '
                                                        'have a warm path to an introduction',
                                                 'delay': 2500}]},
                                     {'text_guide': 'A good first email needs the company’s latest news and a fresh '
                                                    'write-up every time. Our Copilot drafts the brief and the email '
                                                    'from real signals, shaped to each person’s role, for you to '
                                                    'review.',
                                      'marks': [{'sel': '[data-oc-message]',
                                                 'after': '[data-oc-copy]',
                                                 'msg': 'BioLens drafted this from the company’s profile and your fit '
                                                        'criteria',
                                                 'delay': 1500},
                                                {'sel': '[data-oc-more]',
                                                 'after': '[data-oc-copy]',
                                                 'msg': 'Ask for changes in plain words, like “make it shorter”',
                                                 'delay': 2000},
                                                {'sel': '[data-oc-copy]',
                                                 'after': '[data-oc-copy]',
                                                 'msg': 'Send it, and BioLens logs the task in your CRM',
                                                 'delay': 2500}]}],
                           'icon': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>'},
 'deal-intelligence': {'purpose': 'Tell the team what has changed at the accounts they care about, so they reach out '
                                  'at the right moment.',
                       'does': ['Watches news, trials, funding and hiring for each account',
                                'Explains why each signal matters to your company',
                                'Writes an account brief on request, and a weekly digest by email'],
                       'before': 'Signals are scattered across news sites, filings and trial registries, so the team '
                                 'finds out late, or not at all.',
                       'after': 'Signals arrive already explained, with a brief for any account and a Monday email '
                                'that says where to look first.',
                       'outcome': 'The team starts each week knowing which accounts moved and why, instead of '
                                  'searching for it.',
                       'steps': [{'text_guide': 'Keeping up with news, filings and trial registries for every account '
                                                'is a job in itself. Our Copilot watches them all the time and tells '
                                                'you what each signal means for your company.',
                                  'marks': [{'sel': '.dm__cos',
                                             'msg': 'BioLens tracks every account on your list',
                                             'delay': 1800},
                                            {'sel': '.sg__item',
                                             'msg': 'New signals from news, filings and trial registries',
                                             'delay': 2300},
                                            {'sel': '.sg__why',
                                             'msg': 'And why each one matters to you',
                                             'delay': 2800}]},
                                 {'text_guide': 'A brief usually means pulling stage, funding, signals and contacts '
                                                'together by hand. Our Copilot writes it in a minute, with a fit score '
                                                'and who to approach.',
                                  'marks': [{'sel': '.cp__brief-h',
                                             'after': '[data-cp-brief]',
                                             'msg': 'A full account brief, written by BioLens',
                                             'delay': 1500},
                                            {'sel': '.cp__brief-b',
                                             'after': '[data-cp-brief]',
                                             'msg': 'Signals, fit and contacts, pulled together',
                                             'delay': 2000},
                                            {'sel': '[data-cp-download]',
                                             'after': '[data-cp-brief]',
                                             'msg': 'Download it to share with the team',
                                             'delay': 2500}]},
                                 {'text_guide': 'Someone has to check each account every week and write up what moved. '
                                                'Our Copilot does that and emails the team every Monday, so you start '
                                                'the week knowing where to look.',
                                  'marks': [{'sel': '[data-em]',
                                             'nth': 0,
                                             'msg': 'Your Monday brief: what moved, and who to call first',
                                             'delay': 3200},
                                            {'sel': '[data-em]',
                                             'nth': 1,
                                             'msg': 'A digest of new pipeline, as it appears',
                                             'delay': 3700},
                                            {'sel': '[data-em]',
                                             'nth': 2,
                                             'msg': 'A deep dive on one account that matters',
                                             'delay': 4200}]}],
                       'icon': '<path d="M3 12h4l3-8 4 16 3-8h4"/>'},
 'molecule-and-program-intelligence': {'purpose': 'Judge a molecule or program for fit with your company: where it '
                                                  'stands, who makes it, and whether it is worth pursuing.',
                                       'does': ['Lists molecules with their status, score and decision',
                                                'Scores the opportunity and how closely it matches your platform',
                                                'Profiles dosage form, manufacturer, stage, regulatory status and '
                                                'target population, with sources'],
                                       'before': 'The facts about a molecule sit in labels, regulator sites and news, '
                                                 'and someone assembles them by hand for every review.',
                                       'after': 'One profile per molecule, with a score and a source behind every '
                                                'fact.',
                                       'outcome': 'A BD or R&D review that used to take an afternoon takes a few '
                                                  'minutes, and every claim can be traced.',
                                       'steps': [{'text_guide': 'Molecule facts are scattered across labels, regulator '
                                                                'sites and news, and end up in a spreadsheet. Our '
                                                                'Copilot keeps them in one list with status, score and '
                                                                'how closely each matches your platform.',
                                                  'marks': [{'sel': '.mt__pill--score',
                                                             'nth': 0,
                                                             'msg': 'An opportunity score for every molecule',
                                                             'delay': 2600},
                                                            {'sel': '.mt__pill--go',
                                                             'nth': 0,
                                                             'msg': 'A clear decision, ready to act on',
                                                             'delay': 3100},
                                                            {'sel': '.mt__clone-c',
                                                             'nth': 0,
                                                             'msg': 'How closely it matches your platform',
                                                             'delay': 3600}]},
                                                 {'text_guide': 'Dosage form, manufacturer, stage and regulatory '
                                                                'status each come from a different source, and each '
                                                                'needs checking. Our Copilot builds the profile with '
                                                                'an opportunity score and links every fact to its '
                                                                'source.',
                                                  'marks': [{'sel': '.md__ring',
                                                             'msg': 'The opportunity score, built from the facts below',
                                                             'delay': 2200},
                                                            {'sel': '.md__src',
                                                             'nth': 0,
                                                             'msg': 'Every fact comes with its sources',
                                                             'delay': 2700},
                                                            {'sel': '.md__tags',
                                                             'nth': 0,
                                                             'msg': 'Status and key tags at a glance',
                                                             'delay': 3200}]}],
                                       'icon': '<path d="M9 3h6M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2.2h12.4a1.5 1.5 0 0 0 '
                                               '1.3-2.2L14 9V3"/><path d="M7.5 15h9"/>'},
 'conference-prep': {'purpose': 'Make every conference meeting count by knowing who will be there, and what to say, '
                                'before you travel.',
                     'does': ['Tracks the conferences that matter on one calendar',
                              'Shows which of your target companies are exhibiting, speaking or attending',
                              'Writes a meeting prep brief for each company'],
                     'before': 'Teams arrive at a conference with an attendee list and no plan, and meetings depend on '
                               'who remembers what.',
                     'after': 'A prioritised list of companies to meet, and a one-page brief for each meeting.',
                     'outcome': 'Every meeting has a goal, the right contact and current news to open with.',
                     'steps': [{'text_guide': 'Conference dates tend to sit across calendars and emails. Our Copilot '
                                              'tracks the ones that matter and keeps them on one calendar.',
                                'marks': [{'sel': '.cf__head',
                                           'msg': 'Your conference calendar, kept by BioLens',
                                           'delay': 1800},
                                          {'sel': '[data-cf-pick]',
                                           'nth': 0,
                                           'msg': 'A conference BioLens is tracking for you',
                                           'delay': 2300},
                                          {'sel': '[data-cf-pick]',
                                           'nth': 1,
                                           'msg': 'Pick one to see who is going',
                                           'delay': 2800}]},
                               {'text_guide': 'Matching attendee lists to your targets is slow, manual work. Our '
                                              'Copilot already shows which of your companies will be there, what they '
                                              'are doing, and who to meet.',
                                'marks': [{'sel': '.cf2__tabs', 'msg': 'Switch between conferences', 'delay': 1800},
                                          {'sel': '.cf2__role',
                                           'nth': 0,
                                           'msg': 'Their role at the event',
                                           'delay': 2300},
                                          {'sel': '.cf2__fit', 'nth': 0, 'msg': 'How well they fit you', 'delay': 2800},
                                          {'sel': '.cf2__people', 'nth': 0, 'msg': 'Who to meet', 'delay': 3300}]},
                               {'text_guide': 'Researching each company and writing a briefing before every meeting '
                                              'takes real time. Our Copilot writes it, with the goal, why meet, recent '
                                              'signals and what to ask.',
                                'marks': [{'sel': '.cp__brief-h',
                                           'after': '[data-cp-brief]',
                                           'msg': 'A meeting brief, ready before you travel',
                                           'delay': 1500},
                                          {'sel': '.cp__brief-b',
                                           'after': '[data-cp-brief]',
                                           'msg': 'Goal, why meet, who to meet and what to ask',
                                           'delay': 2000},
                                          {'sel': '[data-cp-download]',
                                           'after': '[data-cp-brief]',
                                           'msg': 'Download it for the trip',
                                           'delay': 2500}]}],
                     'icon': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'},
 'crm-sync-and-integrations': {'purpose': 'Keep the CRM current without double entry, so what BioLens finds and what '
                                          'the team sees match.',
                               'does': ['Pushes reviewed accounts to your CRM (Salesforce, Dynamics 365, HubSpot, '
                                        'Zoho)',
                                        'Monitors the accounts already there and keeps them up to date',
                                        'Lets the team edit stage, owner and next step in place'],
                               'before': 'People copy account details into the CRM by hand, so it goes stale and '
                                         'nobody trusts it.',
                               'after': 'Accounts land in the CRM with an owner and a stage, and stay current as '
                                        'things change.',
                               'outcome': 'The CRM becomes a place the team can rely on, with no copying between '
                                          'tools.',
                               'steps': [{'text_guide': 'Getting an account into the CRM usually means copying it in '
                                                        'by hand. Our Copilot adds the accounts you approve, along '
                                                        'with why they matter.',
                                          'marks': [{'sel': '.cr__card',
                                                     'nth': 0,
                                                     'msg': 'An account BioLens found for you',
                                                     'delay': 1800},
                                                    {'sel': '.cr__why',
                                                     'nth': 0,
                                                     'msg': 'Why it matters to you',
                                                     'delay': 2300},
                                                    {'sel': '[data-crm-add]',
                                                     'nth': 0,
                                                     'msg': 'Adds it to your CRM, no data entry',
                                                     'delay': 2800}]},
                                         {'text_guide': 'CRM stages and owners go stale unless someone keeps chasing '
                                                        'the team. Our Copilot keeps watching the accounts and updates '
                                                        'them, and your team can still edit anything.',
                                          'marks': [{'sel': '.cr__pulse',
                                                     'msg': 'BioLens CRM Keeper is watching your accounts',
                                                     'delay': 1800},
                                                    {'sel': '.cr__stages',
                                                     'msg': 'Stages stay up to date as things change',
                                                     'delay': 2300},
                                                    {'sel': '.cr__logos',
                                                     'msg': 'Works with the tools you already use',
                                                     'delay': 2800}]}],
                               'icon': '<path d="M21 12a9 9 0 0 0-15.5-6.2L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 '
                                       '9 0 0 0 15.5 6.2L21 16"/><path d="M21 21v-5h-5"/>'},
 'rfp-build-and-tracking': {'purpose': 'Respond to RFPs faster and more consistently, with the right people answering '
                                       'the right parts.',
                            'does': ['Tracks inbound opportunities and the RFP that arrives',
                                     'Drafts the requirements matrix, answers from approved content and the bid '
                                     'decision memo',
                                     'Routes each open question or decision to the person responsible',
                                     'Tracks sponsor responses after submission and syncs them to the CRM'],
                            'before': 'RFPs arrive as long PDFs, answers are chased by email, and the CRM lags behind '
                                      'what is actually happening.',
                            'after': 'One workspace from intake to award, with every question owned and every update '
                                     'in the CRM.',
                            'outcome': 'The bid team spends its time on decisions, not on chasing and copying.',
                            'steps': [{'text_guide': 'New RFPs land in inboxes and portals, and someone has to spot '
                                                     'and log each one. Our Copilot catches them as they arrive and '
                                                     'records the sponsor, due date and owner.',
                                       'marks': [{'sel': '.rf1__inbound',
                                                  'msg': 'An RFP caught the moment it arrived',
                                                  'delay': 1800},
                                                 {'sel': '.rf1__facts',
                                                  'msg': 'Sponsor, owner and due date, filled in for you',
                                                  'delay': 2300},
                                                 {'sel': '.rf1__sf',
                                                  'msg': 'Kept in sync with Salesforce',
                                                  'delay': 2800}]},
                                      {'text_guide': 'A long RFP means days of reading, listing requirements and '
                                                     'hunting for past answers. Our Copilot does it, drafts the '
                                                     'answers from approved content, and writes the bid memo with a '
                                                     'recommendation.',
                                       'marks': [{'sel': '.rf2__sum',
                                                  'after': '[data-rf-result]',
                                                  'msg': 'Requirements sorted by how ready the answer is',
                                                  'delay': 1500},
                                                 {'sel': '.rf2__table',
                                                  'after': '[data-rf-result]',
                                                  'msg': 'Draft answers, with the source for each',
                                                  'delay': 2000},
                                                 {'sel': '.rf2__tabs',
                                                  'after': '[data-rf-result]',
                                                  'msg': 'And a bid decision memo with a recommendation',
                                                  'delay': 2500}]},
                                      {'text_guide': 'Getting answers means emailing experts one by one and chasing '
                                                     'them. Our Copilot sends each question to the right person with a '
                                                     'due date, and follows up.',
                                       'marks': [{'sel': '.rf3__filters',
                                                  'msg': 'Questions and decisions, sorted by type',
                                                  'delay': 3200},
                                                 {'sel': '.rf3__row',
                                                  'nth': 1,
                                                  'msg': 'Each one has an owner and a due date',
                                                  'delay': 3700},
                                                 {'sel': '.rf3__people',
                                                  'nth': 0,
                                                  'msg': 'Sent to the right person',
                                                  'delay': 4200}]},
                                      {'text_guide': 'Sponsor questions arrive by email, and the CRM is updated later, '
                                                     'if at all. Our Copilot tracks every response and writes each '
                                                     'change back to the CRM.',
                                       'marks': [{'sel': '.rf4__states',
                                                  'msg': 'Where the bid stands, at a glance',
                                                  'delay': 3500},
                                                 {'sel': '.rf4__log',
                                                  'msg': 'Every change, logged as it happens',
                                                  'delay': 4000},
                                                 {'sel': '.rf4__sync',
                                                  'msg': 'And written back to your CRM',
                                                  'delay': 4500}]}],
                            'icon': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path '
                                    'd="M14 3v5h5M9 13h6M9 17h6"/>'},
 'leadership-insights': {'purpose': 'Give leadership a clear view of the market, and of how the team is acting on it.',
                         'does': ['Answers questions by reading across several databases',
                                  'Shows leads, fit, regions and what each team member has done',
                                  'Builds a dashboard you can share with teammates'],
                         'before': 'Leaders wait for reports to be assembled, and team activity lives in separate '
                                   'spreadsheets.',
                         'after': 'Ask a question, get the data, and share a dashboard the whole team can see.',
                         'outcome': 'Leadership sees market shifts and team activity in the same place, whenever they '
                                    'ask.',
                         'steps': [{'text_guide': 'Answering a market question means asking an analyst and waiting for '
                                                  'them to pull from several databases. Our Copilot reads the trial '
                                                  'registries and news, matches them to your accounts, and answers '
                                                  'straight away.',
                                    'marks': [{'sel': '.in__card--table',
                                               'after': '[data-in-result]',
                                               'msg': 'The trials BioLens found at your accounts',
                                               'delay': 1500},
                                              {'sel': '.in__cols',
                                               'after': '[data-in-result]',
                                               'nth': 0,
                                               'msg': 'Trial starts by quarter and phase',
                                               'delay': 2000}]},
                                   {'text_guide': 'Seeing how the team is doing means gathering leads, CRM activity '
                                                  'and email by hand. Our Copilot has already put it together by fit, '
                                                  'region, month and team member.',
                                    'marks': [{'sel': '.in__kpis',
                                               'after': '[data-in-result]',
                                               'msg': 'Leads by fit, as they came in',
                                               'delay': 1500},
                                              {'sel': '.in__bars',
                                               'after': '[data-in-result]',
                                               'nth': 0,
                                               'msg': 'What each team member actioned',
                                               'delay': 2000},
                                              {'sel': '.in__bars',
                                               'after': '[data-in-result]',
                                               'nth': 1,
                                               'msg': 'Which regions the leads came from',
                                               'delay': 2500}]},
                                   {'text_guide': 'A dashboard or deck usually gets built once and sent round. Our '
                                                  'Copilot keeps the dashboard current and shares it with whoever you '
                                                  'choose.',
                                    'marks': [{'sel': '.in__kpis', 'msg': 'Numbers that stay current', 'delay': 2000},
                                              {'sel': '[data-in-export]', 'msg': 'Export them any time', 'delay': 2500},
                                              {'sel': '[data-in-share]',
                                               'msg': 'Share the dashboard with your team',
                                               'delay': 3000}]}],
                         'icon': '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>'}}
