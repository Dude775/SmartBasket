# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-04-24)

**Core value:** Time saving — smart auto-generated weekly grocery list for Israeli families
**Current focus:** Phase 6 — Price Comparison (2/3 plans done)

## Current Position

Phase: 6 of 10 (Price Comparison) — In progress
Plan: 2 of 3 in current phase (done: 06-01, 06-02)
Status: In progress
Last activity: 2026-04-24 — Completed 06-02-PLAN.md (Price comparison API endpoints)

Progress: [██████░░░░] 57% (17/30 plans)

## Performance Metrics

**Velocity:**
- Total plans completed: 15
- Average duration: ~4 min
- Total execution time: ~0.5 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-foundation | 3/3 COMPLETE | 14 min | 4.7 min |
| 02-authentication | 3/3 COMPLETE | ~12 min | ~4 min |
| 03-product-catalog | 3/3 COMPLETE | ~15 min | ~5 min |
| 04-basket-management | 3/3 COMPLETE | ~11 min | ~3.7 min |
| 05-prediction-engine | 3/3 COMPLETE | ~7 min | ~2.3 min |

**Recent Trend:**
- Last 3 plans: 05-01 (~2.5 min), 05-02 (~2.5 min), 05-03 (~2 min)
- Trend: Accelerating — short focused plans executing fast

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
- Prediction: frequency reason takes priority over shelf_life when both rules match same product
- Prediction: 7-day lookahead window for shelf life override (today + 7 days)
- Prediction: minimum 3 saved baskets required before predict() returns results
- Prediction API: insufficient history returns 200 with status='insufficient_history' (not 4xx) — client can show onboarding UI
- Prediction API: insights text strings built at API layer (not model layer) — model stays data-only
- Price: prices_seed.py covers all 269 products (not 200 as planned — products grew in phases 01-05)
- Price: seed() resolves product names to ObjectIds at runtime — portable across DB instances
- Price: compound unique index (product_id, chain) enforces one price per product per chain
- Price API: /prices/compare requires auth (basket is household-private); /prices/product/:id no auth (global data)
- Price API: tie on chain total → both chains marked cheapest: true (intentional — true tie = either is valid)
- Price API: _build_compare_response() pure function separates computation from HTTP layer

### Pending Todos

- Confirm docker-compose up works and /api/health returns 200 (Docker unavailable during execution)

### Blockers/Concerns

None blocking. Note: WSL2 disabled in current bash environment — Docker tests ran logically only.

## Session Continuity

Last session: 2026-04-24 — Completed 06-02-PLAN.md (Price comparison API endpoints)
Stopped at: Phase 6 plan 2 complete — continue with 06-03
Resume file: None — continue with 06-03-PLAN.md
