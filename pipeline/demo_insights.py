"""Segment 7 (Leadership insights): the market question (step 1), the team views (step 2) and the dashboard (step 3).
The trial rows are real signals on Excellgene's tracked accounts (HengRui from ClinicalTrials.gov, Adagene from its press releases). Every count, chart value, team figure and region figure is illustrative sample data."""

MARKET_Q = 'Which of my tracked accounts started new clinical trials this quarter?'
MARKET_STEPS = ['Reading your 40 tracked accounts', 'Searching clinical trial registries', 'Searching company news and press releases', 'Matching trials to accounts and phases', 'Building the table and chart']
MARKET_ANSWER = 'Five trials started across three of your tracked accounts since the quarter began. HengRui opened a Phase 3 study on December 2, and Adagene has three new Phase 1 combinations. Overall, trial starts in your tracked accounts rose from 12 in Q1 to 18 in Q3.'
TRIALS = [
    {'account': 'Jiangsu HengRui Medicine', 'trial': 'HRS-1738 PET/CT diagnostic study in prostate cancer', 'phase': 'Phase 3', 'start': '2026-12-02', 'source': 'ClinicalTrials.gov'},
    {'account': 'Jiangsu HengRui Medicine', 'trial': 'HRS9531 gastric emptying and drug interaction study', 'phase': 'Phase 1', 'start': '2026-11-27', 'source': 'ClinicalTrials.gov'},
    {'account': 'Adagene', 'trial': 'ADG138 first patient dosed', 'phase': 'Phase 1', 'start': 'Nov 2026', 'source': 'GlobeNewswire'},
    {'account': 'Adagene', 'trial': 'Muzastotug + ivonescimab combination launched', 'phase': 'Phase 1', 'start': 'Nov 2026', 'source': 'GlobeNewswire'},
    {'account': 'Adagene', 'trial': 'Muzastotug + INCA33890 first patient dosed', 'phase': 'Phase 1', 'start': 'Nov 2026', 'source': 'GlobeNewswire'},
]
# Trial starts across tracked accounts by quarter, split by phase (illustrative).
CHART = [
    {'q': 'Q1 2026', 'p1': 6, 'p2': 4, 'p3': 2, 'partial': False},
    {'q': 'Q2 2026', 'p1': 7, 'p2': 5, 'p3': 2, 'partial': False},
    {'q': 'Q3 2026', 'p1': 9, 'p2': 6, 'p3': 3, 'partial': False},
    {'q': 'Q4 2026 (to date)', 'p1': 5, 'p2': 2, 'p3': 2, 'partial': True},
]

TEAM_Q = 'How did my team act on new leads last quarter, month on month?'
TEAM_STEPS = ['Reading new leads from BioLens', 'Checking actions in your CRM', 'Checking outreach in your email', 'Grouping by fit, owner and region', 'Building the views']
TEAM_ANSWER = '214 new leads showed up last quarter, up 18% on the quarter before. 38 were high fit. Your team acted on 130 of them, and North America produced the most.'
LEADS = {'total': 214, 'change': '+18%', 'high': 38, 'medium': 96, 'low': 80, 'actioned': 130}
TEAM = [
    {'name': 'Katie Kilgour', 'assigned': 81, 'actioned': 52},
    {'name': 'Uday Ulhe', 'assigned': 62, 'actioned': 41},
    {'name': 'Joeri Kint', 'assigned': 71, 'actioned': 37},
]
REGIONS = [{'name': 'North America', 'n': 98}, {'name': 'Europe', 'n': 71}, {'name': 'Asia-Pacific', 'n': 38}, {'name': 'Rest of world', 'n': 7}]
MONTHS = [{'m': 'Jul', 'high': 6, 'medium': 26, 'low': 29}, {'m': 'Aug', 'high': 12, 'medium': 31, 'low': 25}, {'m': 'Sep', 'high': 20, 'medium': 39, 'low': 26}]
TEAMMATES = ['Uday Ulhe', 'Joeri Kint', 'Katie Kilgour']
