# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-04-24)

**Core value:** Time saving — smart auto-generated weekly grocery list for Israeli families
**Current focus:** Phase 3 — Product catalog data layer + Blueprint + seeder

## Current Position

Phase: 3 of 10 (Product Catalog) — In progress
Plan: 1 of 3 in phase (03-01 done, 03-02 and 03-03 pending)
Status: In progress
Last activity: 2026-04-24 — Completed 03-01-PLAN.md (Product model + 269 Hebrew seed products)

Progress: [███░░░░░░░] 23% (7/30 plans)

## Performance Metrics

**Velocity:**
- Total plans completed: 6
- Average duration: ~4 min
- Total execution time: ~0.4 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-foundation | 3/3 COMPLETE | 14 min | 4.7 min |
| 02-authentication | 3/3 COMPLETE | ~12 min | ~4 min |
| 03-product-catalog | 1/3 IN PROGRESS | ~8 min | ~8 min |

**Recent Trend:**
- Last 3 plans: 02-02 (~5 min), 02-03 (~4 min), 03-01 (~8 min)
- Trend: Stable, ~5 min per plan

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
- Auth: @require_auth decorator validates Bearer JWT AND loads user in one step — g.current_user is full dict
- Auth: 401 errors differentiated: TOKEN_EXPIRED vs UNAUTHORIZED — client can distinguish refresh vs re-login
- Auth: join_household calls Household.add_member() + User.set_household() to sync both sides of relation
- Catalog: Seed data in backend/app/data/ package (not inline in model) — clean separation
- Catalog: Product.seed() returns int (count inserted) — caller can log startup info
- Catalog: ensure_indexes() creates name + category indexes — called once on app startup

### Pending Todos

- Confirm docker-compose up works and /api/health returns 200 (Docker unavailable during execution)

### Blockers/Concerns

None blocking. Note: WSL2 disabled in current bash environment — Docker tests ran logically only.

## Session Continuity

Last session: 2026-04-24 — Completed 03-01-PLAN.md
Stopped at: Phase 3, plan 1 of 3 complete
Resume file: None — continue with 03-02 (Products Blueprint — GET /api/products)
