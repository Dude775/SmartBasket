# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-04-24)

**Core value:** Time saving — smart auto-generated weekly grocery list for Israeli families
**Current focus:** Phase 2 — next phase (Phase 1 complete)

## Current Position

Phase: 2 of 10 (Authentication) — In progress
Plan: 2 of 3 in phase (02-01, 02-02 done)
Status: In progress — 02-03 (JWT middleware / require_auth) is next
Last activity: 2026-04-24 — Completed 02-02-PLAN.md (Register + Login + JWT endpoints)

Progress: [█░░░░░░░░░] 17% (5/30 plans)

## Performance Metrics

**Velocity:**
- Total plans completed: 3
- Average duration: 4.7 min
- Total execution time: ~0.23 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-foundation | 3/3 COMPLETE | 14 min | 4.7 min |
| 02-authentication | 2/3 | 5 min | 2.5 min |

**Recent Trend:**
- Last 5 plans: 01-01 (5 min), 01-02 (8 min), 01-03 (1 min)
- Trend: Accelerating (simpler tasks as foundation solidifies)

*Updated after each plan completion*

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- Scope: Flask (not FastAPI) — simpler, matches existing stack
- Scope: Rule-based prediction (not ML) — fast to build, explainable, v1-sufficient
- Scope: Mock prices in v1 — decouples XML parsing complexity; v2 swaps in real data
- Scope: MongoDB (not PostgreSQL) — flexible schema for catalog + basket history
- Scope: Single household model, no roles — family trust model, simplicity
- Infra: Frontend stub uses Node HTTP server (not static file) — container stays alive, returns 200
- Infra: ./backend:/app volume mount for hot reload in dev without image rebuild
- Backend: CMD is `python run.py` (not `flask run`) — avoids FLASK_APP env var dependency
- Backend: MongoDB failure on startup does NOT crash Flask — /api/health reflects degraded state
- Pattern: Flask extensions initialized via init_app in extensions.py (not inline)
- Pattern: All API routes use Blueprint with /api prefix, imported in app/api/__init__.py
- Pattern: register_error_handlers() called after blueprint registration in create_app()
- Security: FLASK_DEBUG=1 exposes exception type in dev; production always returns generic 500

### Pending Todos

- Confirm docker-compose up works and /api/health returns 200 (Docker unavailable during execution)
- 02-03 JWT middleware will import decode_token from backend/app/auth/tokens.py

### Blockers/Concerns

None blocking. Note: WSL2 disabled in current bash environment — Docker tests ran logically only.

## Session Continuity

Last session: 2026-04-24 — Completed 02-02-PLAN.md
Stopped at: Completed 02-02 — Register + Login + JWT endpoints
Resume file: None — continue with 02-03 (JWT middleware / require_auth decorator)
