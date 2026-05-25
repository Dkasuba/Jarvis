# JARVIS v1 Database Schema and API Contract

## Overview

This specification defines the foundational database schema and API contract for JARVIS v1, a local-first, browser-based, voice-first household operating system designed for finance, business growth, health coaching, research briefings, lead capture, and real-estate strategy. The architecture assumes a Windows 11 desktop as the primary host, a browser-based local web application for the operator experience, a Python/FastAPI backend, and a multi-agent orchestration layer built for explicit stateful workflows.[cite:147][cite:153][cite:151]

The schema is designed around two core principles: structured operational data in PostgreSQL and semantic retrieval via pgvector-compatible embeddings. This approach supports a system that must combine deterministic business logic, permissions, logging, and dashboard queries with memory, doctrine retrieval, and source-aware research workflows.[cite:151][cite:157]

## Design goals

The v1 schema and API are designed to satisfy the following product constraints:

- Two household users with one shared JARVIS identity and separate permissions/context.
- Voice-first interaction with wake phrase, push-to-talk fallback, and visible browser dashboard.
- Daily 2–3 minute Morning Intelligence Brief before the operational check-in.
- Core domains: personal finance, business finance, tax strategy, health coaching, lead capture, research, and Florida-focused real-estate strategy.
- Local-first storage with future-ready integration points for QuickBooks, voice services, and desktop-control tools.
- Balanced automation with safe actions auto-executing and higher-risk actions requiring approval.

## System entities

The v1 domain model should be centered on these entity groups:

| Group | Purpose |
|------|---------|
| Identity and access | Users, households, permissions, sessions, voice profiles |
| Business operations | Businesses, leads, tasks, metrics, notes |
| Finance | Debts, assets, accounts, goals, finance snapshots |
| Health | Health profile, logs, workouts, nutrition targets, habits |
| Research and doctrine | Sources, briefing items, doctrine profiles, research runs |
| Agent runtime | Agent definitions, agent runs, tool actions, approvals |
| Knowledge and memory | Documents, chunks, embeddings, memories |

## Database schema

### 1. Identity and access

#### `households`

Represents the top-level shared household that contains both users and any shared assistant context.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| name | VARCHAR(120) | Household display name |
| timezone | VARCHAR(64) | Default timezone |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `users`

Represents a human user profile such as the operator or Abi.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| household_id | UUID FK | References households.id |
| first_name | VARCHAR(80) | Display name |
| role | VARCHAR(32) | e.g. `owner`, `partner` |
| email | VARCHAR(255) NULL | Optional for v1 |
| is_active | BOOLEAN | Default true |
| preferred_wake_prompt | VARCHAR(120) NULL | Display reminder only |
| morning_window_start | TIME NULL | e.g. 09:30 |
| morning_window_end | TIME NULL | e.g. 10:30 |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `user_profiles`

Stores extended user-level profile data needed by multiple agents.

| Field | Type | Notes |
|------|------|------|
| user_id | UUID PK/FK | References users.id |
| date_of_birth | DATE NULL | Optional |
| height_inches | INTEGER NULL | For health calculations |
| current_weight_lbs | NUMERIC(6,2) NULL | Baseline weight |
| target_weight_lbs | NUMERIC(6,2) NULL | Target weight |
| preferred_briefing_days | JSONB | e.g. all 7 days |
| locale_state | VARCHAR(32) NULL | e.g. Florida |
| locale_city | VARCHAR(64) NULL | Optional onboarding field |
| notes | TEXT NULL | Profile context |

#### `user_permissions`

Defines action scope and access controls per user.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| permission_key | VARCHAR(64) | e.g. `desktop.open_apps`, `finance.view_shared` |
| permission_level | VARCHAR(32) | `allow`, `prompt`, `deny` |
| created_at | TIMESTAMP | Default now |

#### `voice_profiles`

Tracks voice runtime preferences and optional future voice-recognition metadata.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| wake_phrase_primary | VARCHAR(120) | e.g. `Jarvis` |
| wake_phrase_secondary | VARCHAR(160) NULL | e.g. personalized phrase |
| tts_provider | VARCHAR(64) | e.g. `elevenlabs` |
| tts_voice_id | VARCHAR(128) NULL | Provider-specific |
| humor_style | VARCHAR(32) | e.g. `dry` |
| accent_style | VARCHAR(64) | e.g. `british_sophisticated` |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `user_sessions`

Tracks browser/app sessions and active context selection.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| session_type | VARCHAR(32) | `browser`, `voice` |
| active_context | VARCHAR(32) | `self`, `household` |
| started_at | TIMESTAMP | Default now |
| ended_at | TIMESTAMP NULL | Session end |

### 2. Businesses and operations

#### `businesses`

Stores all active businesses for the household.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| household_id | UUID FK | References households.id |
| owner_user_id | UUID FK | References users.id |
| name | VARCHAR(120) | Business name |
| business_type | VARCHAR(64) | e.g. `solar_sales`, `etsy`, `ebay_arbitrage` |
| status | VARCHAR(32) | `active`, `planning`, `paused` |
| description | TEXT NULL | Optional details |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `business_metrics`

Stores time-series KPIs for business dashboards.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| business_id | UUID FK | References businesses.id |
| metric_key | VARCHAR(64) | e.g. `revenue`, `leads_created` |
| metric_value | NUMERIC(14,2) | Numeric KPI value |
| metric_unit | VARCHAR(32) NULL | e.g. `usd`, `count` |
| recorded_for_date | DATE | Metric date |
| source_type | VARCHAR(32) | `manual`, `integration`, `derived` |
| created_at | TIMESTAMP | Default now |

#### `leads`

Manual lead inbox and future CRM seed table.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| business_id | UUID FK | References businesses.id |
| owner_user_id | UUID FK | References users.id |
| source | VARCHAR(64) | e.g. `manual`, `repcard`, `notes`, `voice` |
| lead_name | VARCHAR(160) NULL | Contact name |
| phone | VARCHAR(40) NULL | Optional |
| email | VARCHAR(255) NULL | Optional |
| product_interest | VARCHAR(80) NULL | e.g. `solar`, `roofing` |
| stage | VARCHAR(32) | `new`, `contacted`, `qualified`, `closed`, `lost` |
| estimated_value | NUMERIC(14,2) NULL | Optional |
| next_action_at | TIMESTAMP NULL | Follow-up scheduling |
| notes | TEXT NULL | Freeform details |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `tasks`

Operational tasks generated manually or by agents.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| business_id | UUID FK NULL | Optional business link |
| lead_id | UUID FK NULL | Optional lead link |
| title | VARCHAR(200) | Task title |
| description | TEXT NULL | Task detail |
| task_domain | VARCHAR(32) | `finance`, `business`, `health`, `research`, `real_estate` |
| priority | VARCHAR(16) | `low`, `medium`, `high`, `critical` |
| status | VARCHAR(16) | `open`, `in_progress`, `done`, `cancelled` |
| due_at | TIMESTAMP NULL | Optional due date |
| created_by_type | VARCHAR(32) | `user`, `agent`, `system` |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

### 3. Finance and goals

#### `financial_accounts`

General-purpose account table for cash, debt, and tracking accounts.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| business_id | UUID FK NULL | Optional business-specific account |
| account_name | VARCHAR(120) | Display name |
| account_type | VARCHAR(32) | `checking`, `savings`, `credit`, `loan`, `tracking` |
| institution_name | VARCHAR(120) NULL | Optional |
| last_known_balance | NUMERIC(14,2) NULL | Latest value |
| currency_code | CHAR(3) | Default `USD` |
| source_type | VARCHAR(32) | `manual`, `integration` |
| is_active | BOOLEAN | Default true |
| updated_at | TIMESTAMP | Updated on write |

#### `debts`

More detailed debt table for payoff planning.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| debt_name | VARCHAR(120) | e.g. `Truck Loan`, `Credit Card 1` |
| debt_type | VARCHAR(32) | `auto`, `credit_card`, `personal`, `other` |
| secured_flag | BOOLEAN | Whether collateral-backed |
| current_balance | NUMERIC(14,2) | Outstanding balance |
| minimum_payment | NUMERIC(14,2) NULL | Optional |
| interest_rate_apr | NUMERIC(6,3) NULL | Optional |
| status | VARCHAR(16) | `open`, `closed` |
| updated_at | TIMESTAMP | Updated on write |

#### `assets`

Tracks user assets for net-worth reporting.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| asset_name | VARCHAR(120) | e.g. `Truck`, `Cash`, future rental |
| asset_type | VARCHAR(32) | `vehicle`, `cash`, `property`, `investment` |
| estimated_value | NUMERIC(14,2) | Asset value |
| source_type | VARCHAR(32) | `manual`, `integration`, `derived` |
| updated_at | TIMESTAMP | Updated on write |

#### `goals`

Tracks measurable goals for all domains.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| business_id | UUID FK NULL | Optional business goal |
| domain | VARCHAR(32) | `finance`, `business`, `health`, `real_estate` |
| goal_key | VARCHAR(64) | e.g. `net_worth`, `first_rental`, `weight_loss` |
| target_value | NUMERIC(14,2) NULL | Numeric goal target |
| target_unit | VARCHAR(32) NULL | e.g. `usd`, `lbs`, `count` |
| target_date | DATE NULL | Goal date |
| current_value | NUMERIC(14,2) NULL | Current progress |
| status | VARCHAR(16) | `active`, `achieved`, `paused` |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `finance_snapshots`

Stores daily/weekly aggregate finance state for fast dashboard reads.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK | References users.id |
| snapshot_date | DATE | Date of snapshot |
| net_worth | NUMERIC(14,2) NULL | Aggregate |
| total_debt | NUMERIC(14,2) NULL | Aggregate |
| total_assets | NUMERIC(14,2) NULL | Aggregate |
| cash_on_hand | NUMERIC(14,2) NULL | Optional |
| notes | TEXT NULL | Optional |
| created_at | TIMESTAMP | Default now |

### 4. Health and habits

#### `health_profiles`

Stores health configuration and coaching defaults.

| Field | Type | Notes |
|------|------|------|
| user_id | UUID PK/FK | References users.id |
| training_frequency_per_week | INTEGER NULL | e.g. 3 to 4 |
| training_style | VARCHAR(120) NULL | e.g. `HIIT + weights` |
| eating_style | VARCHAR(160) NULL | e.g. `2 meals + snacks` |
| calorie_target | INTEGER NULL | Future derived target |
| protein_target_grams | INTEGER NULL | Future derived target |
| sleep_target_hours | NUMERIC(4,2) NULL | Future coaching target |
| injuries_limitations | TEXT NULL | Onboarding expansion |
| updated_at | TIMESTAMP | Updated on write |

#### `health_logs`

Daily logging table for health progress.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| log_date | DATE | Daily log date |
| weight_lbs | NUMERIC(6,2) NULL | Optional daily weight |
| workout_type | VARCHAR(80) NULL | e.g. `upper body`, `HIIT` |
| workout_minutes | INTEGER NULL | Optional |
| calories | INTEGER NULL | Optional |
| protein_grams | INTEGER NULL | Optional |
| sleep_hours | NUMERIC(4,2) NULL | Optional |
| notes | TEXT NULL | Optional |
| created_at | TIMESTAMP | Default now |

#### `habits`

Tracks habit definitions tied to consistency logic.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| domain | VARCHAR(32) | `health`, `finance`, `business`, `planning` |
| title | VARCHAR(160) | Habit name |
| trigger_text | VARCHAR(255) | Implementation intention trigger |
| minimum_action | VARCHAR(255) | Minimum viable action |
| target_frequency | VARCHAR(32) | `daily`, `weekly`, etc. |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `habit_logs`

Stores completion events for habits.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| habit_id | UUID FK | References habits.id |
| completed_at | TIMESTAMP | Completion time |
| completion_type | VARCHAR(32) | `minimum`, `full` |
| notes | TEXT NULL | Optional |

### 5. Research, doctrine, and briefing

#### `sources`

Tracks approved and ranked research sources.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| source_name | VARCHAR(160) | Display name |
| source_url | TEXT | Canonical URL |
| source_type | VARCHAR(32) | `news`, `rss`, `blog`, `publication`, `doc` |
| domain_category | VARCHAR(32) | `macro`, `ai`, `solar`, `real_estate`, etc. |
| trust_score | NUMERIC(4,2) | 0 to 10 scale |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

#### `briefing_runs`

Tracks each morning briefing generation event.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| briefing_date | DATE | Usually current date |
| briefing_type | VARCHAR(32) | `morning_intelligence` |
| status | VARCHAR(16) | `pending`, `completed`, `failed` |
| summary_text | TEXT NULL | Final spoken summary |
| total_duration_seconds | INTEGER NULL | Optional target/result |
| created_at | TIMESTAMP | Default now |

#### `briefing_items`

Individual items inside a morning briefing.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| briefing_run_id | UUID FK | References briefing_runs.id |
| category | VARCHAR(32) | `finance`, `macro`, `ai`, `solar`, `real_estate` |
| title | VARCHAR(255) | Item headline |
| why_it_matters | TEXT | Personalized relevance |
| action_signal | VARCHAR(255) NULL | Suggested action or watch item |
| urgency_score | NUMERIC(4,2) | Ranking signal |
| source_id | UUID FK NULL | References sources.id |
| source_url | TEXT NULL | Optional original URL |
| created_at | TIMESTAMP | Default now |

#### `doctrine_profiles`

Encodes strategic and philosophical guidance for agents.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK NULL | Optional user-specific doctrine |
| domain | VARCHAR(32) | `finance`, `business`, `health`, `real_estate` |
| doctrine_name | VARCHAR(160) | e.g. `Profit First`, `Buffett-style discipline` |
| doctrine_summary | TEXT | Human-readable summary |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMP | Default now |

#### `research_runs`

Tracks scheduled or manual research jobs.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| agent_name | VARCHAR(64) | Usually research agent |
| user_id | UUID FK NULL | Optional personalized run |
| focus_area | VARCHAR(64) | e.g. `florida_real_estate`, `solar_industry` |
| run_type | VARCHAR(32) | `scheduled`, `manual` |
| status | VARCHAR(16) | `pending`, `completed`, `failed` |
| result_summary | TEXT NULL | Optional |
| created_at | TIMESTAMP | Default now |

### 6. Knowledge, documents, and memory

#### `documents`

Stores ingested text documents and notes.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK NULL | Optional owner |
| business_id | UUID FK NULL | Optional business tie |
| title | VARCHAR(255) | Document title |
| doc_type | VARCHAR(32) | `note`, `transcript`, `report`, `source_capture` |
| raw_text | TEXT | Full extracted text |
| source_url | TEXT NULL | Optional |
| created_at | TIMESTAMP | Default now |

#### `document_chunks`

Chunked document storage for retrieval and embeddings.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| document_id | UUID FK | References documents.id |
| chunk_index | INTEGER | Sequence index |
| chunk_text | TEXT | Chunk body |
| embedding | VECTOR NULL | pgvector column |
| metadata | JSONB NULL | Optional |
| created_at | TIMESTAMP | Default now |

#### `memories`

Stores extracted long-term memory items for users or household context.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| owner_user_id | UUID FK NULL | Optional |
| household_id | UUID FK NULL | Optional |
| memory_type | VARCHAR(32) | `preference`, `constraint`, `goal_context`, `pattern` |
| content | TEXT | Memory text |
| confidence_score | NUMERIC(4,2) | 0 to 1 or 0 to 10 normalized |
| embedding | VECTOR NULL | pgvector column |
| created_at | TIMESTAMP | Default now |
| updated_at | TIMESTAMP | Updated on write |

### 7. Agent runtime and automation

#### `agents`

Catalog of available agents.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| agent_key | VARCHAR(64) | e.g. `finance_cfo`, `real_estate_ceo` |
| display_name | VARCHAR(120) | Human-friendly name |
| domain | VARCHAR(32) | Major domain |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMP | Default now |

#### `agent_runs`

Tracks every significant agent invocation.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| agent_id | UUID FK | References agents.id |
| user_id | UUID FK NULL | References users.id |
| session_id | UUID FK NULL | References user_sessions.id |
| run_type | VARCHAR(32) | `interactive`, `scheduled`, `background` |
| status | VARCHAR(16) | `pending`, `completed`, `failed` |
| input_summary | TEXT NULL | Request summary |
| output_summary | TEXT NULL | Result summary |
| created_at | TIMESTAMP | Default now |
| completed_at | TIMESTAMP NULL | End time |

#### `automation_policies`

Stores user-level automation settings.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK | References users.id |
| policy_key | VARCHAR(64) | e.g. `desktop.open_apps`, `task.auto_create` |
| default_mode | VARCHAR(16) | `auto`, `prompt`, `deny` |
| updated_at | TIMESTAMP | Updated on write |

#### `automation_actions`

Audit trail of tool or automation actions.

| Field | Type | Notes |
|------|------|------|
| id | UUID PK | Primary key |
| user_id | UUID FK NULL | References users.id |
| agent_run_id | UUID FK NULL | References agent_runs.id |
| action_type | VARCHAR(64) | e.g. `open_app`, `search_file`, `create_task` |
| risk_level | VARCHAR(16) | `safe`, `supervised`, `restricted` |
| approval_status | VARCHAR(16) | `auto`, `approved`, `denied`, `pending` |
| input_payload | JSONB NULL | Action input |
| result_payload | JSONB NULL | Action output |
| created_at | TIMESTAMP | Default now |
| executed_at | TIMESTAMP NULL | Execution time |

## Relationships summary

The most important relationships are:

- One household has many users and businesses.
- One user has one user profile, one health profile, one voice profile, many goals, many leads, many tasks, many finance records, and many habits.
- One business has many leads, metrics, tasks, and documents.
- One briefing run has many briefing items.
- One document has many document chunks.
- One agent has many agent runs.
- One agent run can create many automation actions.

## API contract

The API should use JSON for standard request/response flows and WebSockets for streaming assistant output, active session updates, and future voice event transport. FastAPI has first-class support for WebSockets, which makes it a suitable fit for a live assistant dashboard with incremental responses.[cite:153][cite:156][cite:159]

### API versioning

Base path:

```text
/api/v1
```

### Authentication and session endpoints

#### `POST /auth/session/start`

Starts or restores a browser session.

**Request**

```json
{
  "user_id": "uuid",
  "session_type": "browser"
}
```

**Response**

```json
{
  "session_id": "uuid",
  "user": {
    "id": "uuid",
    "first_name": "Dustin",
    "role": "owner"
  },
  "permissions": [],
  "active_context": "self"
}
```

#### `POST /auth/identify-speaker`

Used after wake phrase or push-to-talk to confirm who is speaking.

**Request**

```json
{
  "prompt_mode": "voice_or_ui",
  "candidate_users": ["uuid-1", "uuid-2"]
}
```

**Response**

```json
{
  "requires_confirmation": true,
  "options": [
    {"user_id": "uuid-1", "label": "Me"},
    {"user_id": "uuid-2", "label": "Abi"}
  ]
}
```

### Onboarding endpoints

#### `GET /onboarding/status/{user_id}`

Returns progress status for unfinished onboarding sections.

#### `POST /onboarding/profile`

Creates or updates baseline onboarding profile.

**Request**

```json
{
  "user_id": "uuid",
  "height_inches": 67,
  "current_weight_lbs": 230,
  "training_frequency_per_week": 4,
  "training_style": "HIIT and weights",
  "eating_style": "2 larger meals with snacks",
  "locale_state": "Florida"
}
```

### Morning briefing endpoints

#### `POST /briefings/generate`

Generates or regenerates a morning intelligence brief.

**Request**

```json
{
  "user_id": "uuid",
  "briefing_date": "2026-05-24",
  "force_refresh": false
}
```

**Response**

```json
{
  "briefing_run_id": "uuid",
  "status": "completed",
  "summary_text": "Here is your morning intelligence brief...",
  "items": []
}
```

#### `GET /briefings/today/{user_id}`

Returns today’s cached briefing and items.

#### `GET /briefings/history/{user_id}`

Returns prior briefing runs.

### Daily check-in endpoints

#### `POST /checkins/daily`

Creates the daily command-center payload.

**Request**

```json
{
  "user_id": "uuid",
  "date": "2026-05-24"
}
```

**Response**

```json
{
  "finance": {},
  "health": {},
  "tasks": [],
  "lead_followups": [],
  "consistency_status": {},
  "recommended_focus": {
    "business": "string",
    "health": "string"
  }
}
```

#### `POST /checkins/daily/complete`

Persists completion, choices, and notes.

### Leads endpoints

#### `POST /leads`

Creates a new manual lead.

**Request**

```json
{
  "owner_user_id": "uuid",
  "business_id": "uuid",
  "source": "manual",
  "lead_name": "Jane Doe",
  "phone": "555-000-0000",
  "product_interest": "solar",
  "notes": "Met at neighborhood appointment"
}
```

#### `GET /leads`

Supports filtering by owner, business, stage, and due follow-up.

#### `PATCH /leads/{lead_id}`

Updates stage, notes, estimated value, or next action date.

#### `POST /leads/{lead_id}/task`

Creates a follow-up task from a lead.

### Task endpoints

#### `GET /tasks`

Returns tasks by user, date, and status.

#### `POST /tasks`

Creates a task manually or from agent action.

#### `PATCH /tasks/{task_id}`

Updates status, priority, due date, or notes.

### Finance endpoints

#### `GET /finance/summary/{user_id}`

Returns high-level finance dashboard data.

#### `POST /finance/debts`

Adds or updates a debt record.

#### `POST /finance/assets`

Adds or updates an asset record.

#### `POST /finance/snapshot`

Creates a net-worth snapshot.

### Health endpoints

#### `GET /health/summary/{user_id}`

Returns health dashboard summary and trends.

#### `POST /health/logs`

Creates a new health log entry.

#### `POST /habits`

Creates a habit definition.

#### `POST /habits/{habit_id}/complete`

Marks a habit complete.

### Research and source endpoints

#### `GET /sources`

Returns current active sources.

#### `POST /sources`

Adds a new trusted source.

#### `PATCH /sources/{source_id}`

Updates trust score, category, or active status.

#### `POST /research/run`

Triggers a targeted research run such as Florida real estate or solar updates.

### Real-estate strategy endpoints

#### `POST /real-estate/strategy/query`

Submits a strategy question to the real-estate CEO agent.

**Request**

```json
{
  "user_id": "uuid",
  "question": "Given my debt and current goal, what is the smartest path toward a first Florida rental using creative finance?",
  "market_focus": "florida"
}
```

**Response**

```json
{
  "agent_run_id": "uuid",
  "answer": "string",
  "recommended_actions": [],
  "watch_items": []
}
```

### Agent endpoints

#### `POST /agents/run`

Generic endpoint for internal or admin-triggered agent execution.

#### `GET /agents/runs/{user_id}`

Returns historical agent runs.

### Automation endpoints

#### `GET /automation/policies/{user_id}`

Returns current automation defaults.

#### `PATCH /automation/policies/{user_id}`

Updates default modes for action classes.

#### `POST /automation/actions/approve`

Approves a pending supervised action.

### Desktop-assist endpoints

These endpoints act as contracts for the future local automation layer.

#### `POST /desktop/open-app`

#### `POST /desktop/switch-window`

#### `POST /desktop/search-files`

#### `POST /desktop/show-on-monitor`

Each of these should create an `automation_actions` audit record before and after execution.

## WebSocket contract

A live assistant experience should use WebSockets for event streaming rather than polling.

### `GET /ws/session/{session_id}`

Suggested event types:

- `assistant.partial_text`
- `assistant.final_text`
- `assistant.audio_ready`
- `briefing.item`
- `task.created`
- `lead.updated`
- `automation.pending_approval`
- `automation.executed`
- `screen.context_changed`
- `voice.state_changed`

Example event payload:

```json
{
  "event_type": "assistant.partial_text",
  "session_id": "uuid",
  "timestamp": "2026-05-24T13:55:00Z",
  "payload": {
    "text": "Your Florida real-estate watchlist shows..."
  }
}
```

## Permission model

The automation layer should use three action classes:

| Class | Default behavior | Examples |
|------|------------------|----------|
| Safe | Auto-run | create task, open dashboard pane, show source card |
| Supervised | Ask first | open external app, modify a lead, run multi-step desktop action |
| Restricted | Never auto-run | irreversible destructive actions, financial filing, legal decisions |

This aligns with the stated balanced-automation requirement while allowing later user customization. The API and schema should therefore preserve action type, risk level, approval state, and actor identity for every automation event.[cite:147][cite:153]

## Recommended implementation order

The best implementation order for v1 is:

1. Create SQLModel models for identity, users, businesses, goals, debts, health profiles, leads, habits, tasks, sources, briefing runs, and automation policies.
2. Add Alembic migrations and seed data for the initial household and default agents.
3. Build the onboarding, morning briefing, daily check-in, lead inbox, and finance/health summary endpoints.
4. Build the React command-center screens against the API contract.
5. Add WebSocket session streaming.
6. Add voice runtime integration.
7. Add research scheduling, desktop actions, and real-estate strategy flows.

This order minimizes rework because the front end, voice runtime, and agents will all depend on stable identities, permissions, goals, leads, and summary payloads. Schema-first foundations are particularly valuable for FastAPI systems that combine structured data, background workflows, and real-time UI updates.[cite:160][cite:162][cite:168]

## Open items for onboarding rather than schema blocking

The following items can remain onboarding-time configuration rather than blocking the schema or API design:

- exact city or metro focus in Florida
- food restrictions and preferences
- Abi’s health goals and coaching depth
- final trusted-source list and trust scoring adjustments
- exact TTS voice selection and tone tuning
- future QuickBooks and external integration credentials

None of these require a schema redesign if the tables and endpoints above are implemented as described.
