# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-04-24)

**Core value:** Time saving — smart auto-generated weekly grocery list for Israeli families
**Current focus:** Phase 4 — Basket Management COMPLETE → ready for Phase 5

## Current Position

Phase: 5 of 10 (Prediction Engine) — In progress
Plan: 1 of 3 in phase (done: 05-01)
Status: In progress — Phase 5 started
Last activity: 2026-04-24 — Completed 05-01-PLAN.md (frequency analysis foundation)

Progress: [████░░░░░░] 43% (13/30 plans)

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
| 03-product-catalog | 3/3 COMPLETE | ~15 min | ~5 min |
| 04-basket-management | 3/3 COMPLETE | ~11 min | ~3.7 min |
| 05-prediction-engine | 1/3 in progress | ~2 min | ~2 min |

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
- Catalog: Seeder wired inside existing MongoDB try block in create_app() — MongoDB failure still does not crash Flask
- Basket: Two-status model draft (mutable) -> saved (immutable), enforced at model layer with ValueError
- Basket: update_item() upserts — updates quantity if product_id found, appends new item if not
- Basket: Household ownership checked at API layer via g.current_user["household_id"]
- Templates: Items use product_name (not product_id) — portable across DB instances; frontend resolves via /api/products?q=
- Templates: GET /api/baskets/templates requires no auth — static global data, not household-specific
- Templates: /baskets/templates route registered before /baskets/<basket_id> — Flask route order is significant
- Prediction: avg_interval_days returns None (not 0) for single-appearance products — prevents false zero signal
- Prediction: appearances list dropped from compute_frequency() output — downstream consumers need scalar only
- Infra: Python environment is 3.7.4 — use from __future__ import annotations + typing.List/Dict for type hints

### Pending Todos

- Confirm docker-compose up works and /api/health returns 200 (Docker unavailable during execution)

### Blockers/Concerns

None blocking. Note: WSL2 disabled in current bash environment — Docker tests ran logically only.

## Session Continuity

Last session: 2026-04-24 — Completed 05-01-PLAN.md (frequency analysis)
Stopped at: Phase 5 Plan 1 complete — continue with 05-02
Resume file: None — continue with 05-02 (confidence scorer)
