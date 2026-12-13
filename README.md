# Lunartree GTM

Internal go-to-market tools and customer-facing pages for Lunartree, built as one Django app.

## Apps

One codebase and one Postgres database, deployed three times on Vercel. The `APP_MODE` variable decides what each deployment serves.

| App | `APP_MODE` | Address | Who it is for | Sign-in |
|---|---|---|---|---|
| Pipeline | `pipeline` | `pipeline.lunartreedata.live` | Lunartree team | Email and password |
| Product usage | `usage` | `usage.lunartreedata.live` | Lunartree team | Email and password |
| Customer portal | `sharepoint` | `sharepoint.lunartreedata.live` | Customers and team | Emailed 6-digit code |

`APP_MODE=all` (the default) serves Pipeline and Product usage together, which is convenient locally.

### Pipeline

- **Pipeline:** accounts, deal stages, scores and predicted timeline, with a page per account (buying thesis, people, meetings, emails) and JSON/PDF downloads
- **Actions:** next actions across all accounts
- **Playbook and rules:** healthy usage by stage, and the criteria behind each deal stage
- **Outreach:** campaigns with ordered steps and an audience
- **Internal docs:** HTML documents viewed in a sandbox
- **Mapped universe:** relevant companies, as a list or a world map
- **Health check:** which account fields are still empty
- **Daily digest:** pipeline summary emailed by a Vercel cron
- **Django admin:** users, accounts, digest recipients and portal responses

### Product usage

PostHog activity joined to pipeline accounts by email domain: overview, funnel, accounts, recordings, digest health, users, daily activity and unmatched users, with optional AI summaries.

**Feature track** is the product roadmap: features with priority, goals, effort, status, design, development and QA stages, a priority score and release dates. It has a board, table, goals, priority map and timeline view, and an Add feature dialog.

### Customer portal

A shared setup questionnaire for a customer team, with tabs, progress, estimated time left and autosave. It serves only the sign-in and portal pages: no pipeline, usage or admin.

## Architecture

```
config/       settings and top-level URLs (switches on APP_MODE)
accounts/     users (email login), password and one-time code sign-in
pipeline/     pipeline tracker, product usage, digest, integrations
sharepoint/   customer portal and questionnaire
templates/    shared layouts
static/       CSS, JavaScript, fonts
vercel.json   daily digest schedule
```

- **Stack:** Python, Django, server-rendered templates, plain JavaScript, WhiteNoise
- **Data:** Postgres (Neon) when `DATABASE_URL` is set, otherwise local SQLite
- **Services:** Resend (email), PostHog (usage), OpenAI or Groq (summaries)
- **Access:** team users have a blank `portal` field. Customer users have it set, have no password, and can open only their own portal.

## Data fields

Models are the source of truth: `*/models.py`. Standard `id` and timestamp columns are mostly omitted below.

### Users

| Table | Fields |
|---|---|
| `User` | email, name, portal, is_active, is_staff |
| `LoginCode` | email, code_hash, created_at, attempts, used |

### Accounts

`Account` is the central record.

| Group | Fields |
|---|---|
| Company | name, segment, domain, logo_url, deal_value, sales_marketing_team, team_size_source, advisors |
| What they do | what_they_do, what_they_service, who_they_service |
| Focus | modality, therapeutic_focus, trial_phase, geography |
| Ideal customer | icp, icp_source |
| Deal snapshot | buyer, champion, users, blockers, must_happen, biggest_risk |
| Next action | next_action, next_action_owner, next_action_date |
| Usage checks | usage_tried, usage_value, usage_onboarded, integration_started |
| Buying thesis | why_buy, pain_now, who_cares, buying_first, before_pay, expand_when, why_not |
| Commercial path | trial_note, expected_credits, pilot_value, pilot_date, annual_value, annual_date, expansion_trigger |

Linked to an account:

| Table | Fields |
|---|---|
| `StageProgress` | stage (1 to 12), done, why, target_date, criteria |
| `MeetingNote` | title, held_on, who, problems, tools, showed, questions, landed, pushback |
| `TimelineEvent` | date, kind, text |
| `SentEmail` | sent_on, subject, recipients, body |
| `Task` | title, owner, due_date, done |

The score is the sum of completed stage weights: stages 1 to 4 count 5% each, stages 5 to 12 count 10% each.

### Market, outreach and other

| Table | Fields |
|---|---|
| `MappedCompany` | map_id, name, domain, url, logo_url, segment, sub_type, product_category, address, city, state, state_name, postal_code, country, world_region, latitude, longitude, geo_source, employee_count, linkedin_url, source |
| `MappedPerson` | company, domain, source_id, name, title, email, phone, linkedin_url, role, warm_via |
| `Campaign` | name, tag, brief |
| `CampaignStep` | campaign, position, kind, subject, note, wait_days |
| `CampaignPerson` | campaign, position, name, title, company, email, phone, linkedin_url, note |
| `StepDone` | person, step, done_at |
| `UsageStage` | order, name, window, healthy, credits, moves_on, gate |
| `UsageInsight` | tab, days, content, generated_by, generated_at |
| `DigestRecipient` | email, name, active |
| `InternalDoc` | title, note, html |
| `Feature` | jtbds (many `FeatureJTBD`), requested_by (many `Account`), title, area, priority, goals, effort_days, status, problem, details, metrics, source, owner, start_date, expected_release, dependencies, risks, design_status, dev_status, qa_status, blocked, blocker_notes, reach, impact, confidence, actual_release, review_status, impact_assessment, communicated, iteration_needed, next_steps |
| `FeatureGoal` | code, name (G0 to G6, edited in the admin) |

### Customer portal responses

`TeamSetupResponse` holds one shared row per portal. Question wording and options live in `sharepoint/questions.py`.

| # | Field | Topic | Type |
|---|---|---|---|
| 1 | `fit_factors` | Factors used to judge fit | Multi-select |
| 2 | `high_fit` | High-fit characteristics | Multi-select |
| 3 | `medium_fit` | Medium-fit characteristics | Multi-select |
| 4 | `low_fit` | Low-fit or not-a-fit characteristics | Multi-select |
| 5 | `fit_method` | How overall fit is determined | Single choice |
| 6 | `filters` | Targeting filters, by group | Multi-select |
| 7 | `divisions` | Divisions to consider | Multi-select |
| 8 | `stakeholders` | Stakeholders usually contacted | Multi-select |
| 9 | `priority_stakeholders` | Stakeholders to prioritise | Multi-select |
| 10 | `additional_inputs` | Inclusions and exclusions | Free text |

Questions 1 to 9 also have a `<field>_other` text column, and `filters_group_other` holds the "Other" text for each filter group in question 6. The row records `portal`, `updated_at` and `updated_by`.

## Local setup

Requires Python 3.12 or newer.

```bash
git clone https://github.com/siddharthLT/LTPipeline.git
cd LTPipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://localhost:8000>. With no `.env` file the app uses a local SQLite database and debug mode, which is all you need to start. A new database has little data in it.

### Environment variables

To change the defaults, create a `.env` file in the project root (`.env.example` is a starting point). It is ignored by Git. Never commit keys or connection strings.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret; required in production |
| `DEBUG` | Defaults to `true`; set `false` in production |
| `DATABASE_URL` | Postgres connection; leave unset for SQLite |
| `APP_MODE` | `all`, `pipeline`, `usage` or `sharepoint` |
| `RESEND_KEY`, `DIGEST_FROM` | Sign-in codes and digest email |
| `CRON_SECRET` | Protects the digest cron route |
| `DIGEST_BASE_URL` | Address used for links in the digest |
| `PIPELINE_URL` | Lets Product usage link to account pages |
| `POSTHOG_API_TRACKER`, `POSTHOG_HOST`, `POSTHOG_PROJECT_IDS` | Product usage data |
| `OPENAI_KEY` or `GROQ_KEY` | AI summaries |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Extra domains beyond those built in |
| `OTP_CONSOLE` | Local only: print sign-in codes instead of emailing them |

> If you copy `.env.example`, remove or replace the placeholder `DATABASE_URL`, and set `DEBUG=true`.

### Running the customer portal locally

```bash
python manage.py create_portal_user test@example.com --portal stevanato
APP_MODE=sharepoint DEBUG=true OTP_CONSOLE=1 python manage.py runserver
```

The sign-in code is printed in the terminal.

### Tests

```bash
DATABASE_URL= python manage.py test
```

The empty `DATABASE_URL` keeps tests on SQLite even if your `.env` points elsewhere.

## Deployment

Pushing to `main` deploys all three Vercel projects. Variables are set per project in Vercel, and changes apply from the next deployment.

Migrations are **not** run during deployment. Apply them to the production database before pushing code that depends on them:

```bash
python manage.py migrate
```

## Access and help

Contact [siddharth@lunartree.bio](mailto:siddharth@lunartree.bio).
