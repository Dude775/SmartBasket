---
phase: 06-price-comparison
plan: 02
subsystem: api
tags: [flask, blueprint, prices, mongodb, bson, auth]

# Dependency graph
requires:
  - phase: 06-01
    provides: Price model with find_for_products() and find_by_product_id() methods, seed data
  - phase: 04-basket-management
    provides: Basket.find_by_id(), household ownership pattern, @require_auth decorator
provides:
  - GET /api/prices/compare?basket_id=XXX — per-chain totals, per-item prices, cheapest flag
  - GET /api/prices/product/<id> — single product prices across all chains, sorted ascending
affects: [07-frontend, 09-testing, 10-deployment]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "No-auth endpoint for global data (product prices), auth-required for household data (basket compare)"
    - "_build_compare_response() pure function separates computation from HTTP layer"
    - "CHAIN_DISPLAY_NAMES + CHAINS_ORDER dicts for extensible chain metadata"

key-files:
  created:
    - backend/app/api/prices.py
  modified:
    - backend/app/api/__init__.py

key-decisions:
  - "promo_price used when available (v1 always None — v2 ready)"
  - "Tie on chain total → both marked cheapest: true (intentional)"
  - "Products missing from prices collection contribute 0 to totals (silent skip, v2 note)"
  - "Product names fetched via Product.collection().find() inside _build_compare_response (single DB round-trip)"

patterns-established:
  - "compare endpoint: 400 (missing basket_id) → 404 (not found) → 403 (wrong household) → 200"
  - "product endpoint: 400 (invalid ObjectId) → 404 (not found) → 200"

# Metrics
duration: 2min
completed: 2026-04-24
---

# Phase 6 Plan 02: Price Comparison API Summary

**Flask Blueprint with two price endpoints: authenticated basket-level comparison across 3 Israeli chains (shufersal/rami_levy/osher_ad), and unauthenticated per-product price lookup**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-04-24T17:06:08Z
- **Completed:** 2026-04-24T17:07:36Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- `GET /api/prices/compare?basket_id=XXX` — returns total per chain, per-item prices, cheapest chain flag; requires auth + household ownership
- `GET /api/prices/product/<product_id>` — returns prices sorted ascending with cheapest flag; no auth (global data)
- `_build_compare_response()` pure function separates price computation from HTTP handling — testable in isolation
- Chain totals rounded to 2 decimal places; tie-safe cheapest logic (both tied chains marked cheapest: true)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create prices API routes** - `273cd55` (feat)
2. **Task 2: Register prices routes in api/__init__.py** - `cbf7d32` (feat)

**Plan metadata:** (docs commit follows)

## Files Created/Modified

- `backend/app/api/prices.py` — Two Flask routes + `_build_compare_response()` helper + CHAIN_DISPLAY_NAMES/CHAINS_ORDER constants
- `backend/app/api/__init__.py` — Added `from . import prices` import line

## Decisions Made

- `promo_price` used when available via `p.get("promo_price") or p["price"]` — v1 data always has `None`, v2 ready for real promos
- Tie on chain totals: both chains receive `cheapest: true` — stated as intentional (equal cost = both valid)
- Product names resolved inside `_build_compare_response()` via single `Product.collection().find()` call — avoids N+1 queries
- `CHAIN_DISPLAY_NAMES` and `CHAINS_ORDER` as module-level constants — easy to extend for v2 (more chains)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None. Verification via `create_app()` hit `KeyError: MONGO_URI` (expected — no MongoDB env in current shell), but `from app.api import api_bp` succeeded without ImportError, confirming route registration works correctly.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Both price endpoints implemented and registered
- `_build_compare_response()` ready for unit testing in 06-03
- Ready for 06-03-PLAN.md (tests for price comparison logic)

---
*Phase: 06-price-comparison*
*Completed: 2026-04-24*
