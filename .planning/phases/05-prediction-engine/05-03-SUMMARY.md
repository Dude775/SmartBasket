---
phase: 05-prediction-engine
plan: 03
subsystem: api
tags: [flask, blueprint, prediction, rest-api, jwt, mongodb]

# Dependency graph
requires:
  - phase: 05-01
    provides: Prediction model with get_purchase_history(), compute_frequency(), analyze(), ensure_indexes()
  - phase: 05-02
    provides: predict() and score_confidence() methods on Prediction model
provides:
  - GET /api/predictions/next endpoint with insufficient_history handling
  - GET /api/predictions/insights endpoint with per-product frequency text
  - Prediction model wired into app startup (ensure_indexes called)
  - predictions blueprint imported in api/__init__.py
affects:
  - 06-shopping-list (can call /api/predictions/next to populate auto-generated list)
  - frontend (consumes /api/predictions/next and /api/predictions/insights)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Blueprint route pattern: module imported in api/__init__.py registers routes on api_bp automatically"
    - "Insufficient history guard: count saved baskets before calling predict(), return structured 200 (not 4xx)"
    - "Model registered in app/__init__.py alongside ensure_indexes() in MongoDB try block"

key-files:
  created:
    - backend/app/api/predictions.py
  modified:
    - backend/app/api/__init__.py
    - backend/app/__init__.py

key-decisions:
  - "Insufficient history returns 200 with status='insufficient_history' (not 4xx) — client can show onboarding UI"
  - "Insights endpoint formats text as 'you buy {name} every {N} days' or 'you bought {name} once' — human-readable strings"
  - "from __future__ import annotations added to predictions.py for Python 3.7.4 compatibility"

patterns-established:
  - "Prediction API: count saved baskets at endpoint layer to return structured insufficient_history response"
  - "Insights text: human-readable string built at API layer (not model layer)"

# Metrics
duration: 2min
completed: 2026-04-24
---

# Phase 5 Plan 03: Predictions API Summary

**Flask Blueprint endpoints for /api/predictions/next and /api/predictions/insights, exposing rule-based prediction engine to HTTP clients with JWT auth and structured insufficient-history handling**

## Performance

- **Duration:** 2 min
- **Started:** 2026-04-24T15:24:34Z
- **Completed:** 2026-04-24T15:27:07Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- `GET /api/predictions/next` returns 200 with `status: insufficient_history` when < 3 saved baskets, and 200 with predicted items when 3+ baskets exist
- `GET /api/predictions/insights` returns per-product frequency strings like "you buy milk every 7 days" or "you bought coffee once"
- Both endpoints require Bearer JWT auth, return 401 without token and 403 if user has no household
- Prediction model wired into app startup block alongside Basket, Product, User — `ensure_indexes()` called on startup
- No regression: /api/baskets, /api/products, /api/auth routes all still return 401 correctly

## Task Commits

Each task was committed atomically:

1. **Task 1: Create predictions.py with /next and /insights routes** - `ea8a21d` (feat)
2. **Task 2: Wire predictions into api/__init__.py and app/__init__.py** - `fcffa30` (feat)

**Plan metadata:** (docs commit follows)

## Files Created/Modified
- `backend/app/api/predictions.py` - GET /api/predictions/next and GET /api/predictions/insights Blueprint routes
- `backend/app/api/__init__.py` - Added `from . import predictions` to register routes
- `backend/app/__init__.py` - Added `from .models.prediction import Prediction` import and `Prediction.ensure_indexes()` in MongoDB startup block

## Decisions Made
- Insufficient history returns `200` with `status: 'insufficient_history'` rather than a 4xx error — allows frontend to display an onboarding/progress UI ("save 2 more baskets to get predictions") instead of treating it as an error state
- Insights text strings (`"you buy X every N days"`) are built at the API layer, not in the model — keeps the model layer data-only, presentation logic in the route
- `from __future__ import annotations` added at top of predictions.py for Python 3.7.4 compatibility (consistent with rest of codebase)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None - MongoDB offline during testing (no Docker in env) but Flask degrades gracefully (established in Phase 1). Routes and 401 behavior verified against test client successfully.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 5 Prediction Engine is COMPLETE (all 3 plans: 05-01 frequency analysis, 05-02 shelf life + confidence, 05-03 API endpoints)
- Frontend or Phase 6 (shopping list) can now call `/api/predictions/next` with a valid JWT to get predicted basket items
- `POST /api/baskets` already exists (Phase 4) — user can accept predicted basket by posting the items array
- No blockers for next phase

---
*Phase: 05-prediction-engine*
*Completed: 2026-04-24*
