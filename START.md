# JARVIS v1 — Startup Guide

## Prerequisites

- Python 3.11+
- Node 18+
- PostgreSQL 15+ with pgvector extension

## 1. Database setup

```bash
psql -U postgres
CREATE USER jarvis WITH PASSWORD 'jarvis';
CREATE DATABASE jarvis_db OWNER jarvis;
\c jarvis_db
CREATE EXTENSION IF NOT EXISTS vector;
```

## 2. Backend

```bash
cd backend
cp .env.example .env
# Edit .env — set DATABASE_URL and any API keys

pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Seed data (Dustin, Abi, businesses, agents, etc.)
python -m seed.seed

# Start API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs at: http://localhost:8000/docs

## 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard at: http://localhost:5173

## Key UUIDs (from seed data)

| Entity | UUID |
|--------|------|
| Household | `00000000-0000-0000-0000-000000000001` |
| Dustin | `00000000-0000-0000-0000-000000000010` |
| Abi | `00000000-0000-0000-0000-000000000011` |
| Solar Business | `00000000-0000-0000-0000-000000000020` |
| eBay Business | `00000000-0000-0000-0000-000000000021` |
| Etsy Business | `00000000-0000-0000-0000-000000000022` |

## Architecture overview

```
JARVIS/
├── backend/
│   ├── app/
│   │   ├── main.py          — FastAPI app entry point
│   │   ├── config.py        — Settings from .env
│   │   ├── database.py      — SQLAlchemy engine + session
│   │   ├── enums.py         — All domain enums
│   │   ├── models/          — SQLAlchemy 2.x models (7 domain files)
│   │   ├── schemas/         — Pydantic request/response DTOs
│   │   ├── routers/         — FastAPI route handlers
│   │   ├── services/        — Domain service classes
│   │   └── websocket/       — WS manager + typed event system
│   ├── alembic/             — Migration environment + initial migration
│   └── seed/                — Reproducible seed data script
└── frontend/
    └── src/
        ├── App.tsx           — Main layout + data orchestration
        ├── api/client.ts     — Typed API calls
        ├── hooks/            — useWebSocket hook
        ├── types/            — TypeScript types (mirrors Pydantic schemas)
        └── components/       — Dashboard panels
```

## Phase status

- [x] Phase A: Backend skeleton, models, Alembic migration
- [x] Phase B: Routers, services, seed data
- [x] Phase C: React Morning Command Center
- [x] Phase D: WebSocket event scaffolding
- [ ] Phase 5: Voice shell (wake word, STT/TTS, interruption handling)
- [ ] Phase 6: Research scheduling, Florida watchlists, desktop automation
