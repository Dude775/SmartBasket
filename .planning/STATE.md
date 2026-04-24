# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-04-24)

**Core value:** Time saving — smart auto-generated weekly grocery list for Israeli families
**Current focus:** Phase 7 — Frontend Shell (next phase)

## Current Position

Phase: 7 of 10 (Frontend Shell) — In progress
Plan: 1 of 3 in current phase (done: 07-01)
Status: In progress
Last activity: 2026-04-24 — Completed 07-01-PLAN.md (React+Vite scaffold + RTL config)

Progress: [███████░░░] 63% (19/30 plans)

## Performance Metrics

**Velocity:**
- Total plans completed: 18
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
| 06-price-comparison | 3/3 COMPLETE | ~5 min | ~1.7 min |

**Recent Trend:**
- Last 3 plans: 06-01 (~2 min), 06-02 (~2 min), 06-03 (~1.5 min)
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
- Infra: Frontend replaced with React+Vite+TypeScript+Tailwind (RTL Hebrew, Vite proxy /api->backend:5000)
- Infra: Docker hot-reload: ./frontend:/app + anonymous /app/node_modules volume
- Infra: Frontend stub uses Node HTTP server (not static file) — container stays alive, returns 200 [SUPERSEDED by React+Vite]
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
- Price v2: branch_id=None in v1; v2 will use branch identifier strings for store-level pricing
- Price v2: promo_price=None in v1; v2 will pull real sale prices from IL supermarket XML feeds
- Price v2: compound index migration path documented in ensure_indexes() — no schema changes needed for 49 chains

### Pending Todos

- Confirm docker-compose up works and /api/health returns 200 (Docker unavailable during execution)

### Blockers/Concerns

None blocking. Note: WSL2 disabled in current bash environment — Docker tests ran logically only.

## Session Continuity

Last session: 2026-04-24 — Completed 07-01-PLAN.md
Stopped at: Phase 7, Plan 1 complete — ready for 07-02 (auth pages)
Resume file: None — run /gsd:execute-phase 7
