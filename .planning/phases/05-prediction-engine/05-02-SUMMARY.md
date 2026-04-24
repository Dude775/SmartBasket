---
phase: 05-prediction-engine
plan: 02
subsystem: api
tags: [flask, mongodb, prediction, confidence-scoring, shelf-life, frequency-rule]

# Dependency graph
requires:
  - phase: 05-01
    provides: Prediction.analyze() with get_purchase_history() + compute_frequency()
provides:
  - Prediction.score_confidence() — returns high/medium/low based on appearance_count and avg_interval_days
  - Prediction.predict() — main entry point: applies frequency rule + shelf life override, returns predicted basket items
affects:
  - 05-03 (prediction API endpoint consumes Prediction.predict())

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Lazy imports inside method body (Basket, Product) to avoid circular imports in predict()
    - timedelta used for shelf life expiry window calculation (today + 7 days lookahead)

key-files:
  created: []
  modified:
    - backend/app/models/prediction.py
    - backend/app/models/user.py
    - backend/app/models/basket.py
    - backend/app/models/household.py
    - backend/app/models/product.py
    - backend/app/auth/tokens.py

key-decisions:
  - "Frequency takes priority over shelf_life when both rules match same product"
  - "Minimum 3 saved baskets required before predict() returns results (guard against noise)"
  - "Shelf life override includes items with expiry_predicted <= today + 7 days (7-day lookahead)"

patterns-established:
  - "score_confidence: high >= 5 appearances + interval; medium >= 3; low = everything else including None interval"
  - "predict() uses direct mongo query for saved-only count (not Basket.count_by_household)"
  - "All model files use from __future__ import annotations for Python 3.7.4 compatibility"

# Metrics
duration: 3min
completed: 2026-04-24
---

# Phase 5 Plan 02: Shelf Life + Confidence Scoring Summary

**predict() and score_confidence() added to Prediction model — frequency rule + 7-day shelf life lookahead returns confidence-scored basket predictions**

## Performance

- **Duration:** 3 min
- **Started:** 2026-04-24T15:19:06Z
- **Completed:** 2026-04-24T15:22:35Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments

- score_confidence() assigns high/medium/low based on appearance_count and avg_interval_days
- predict() applies frequency rule (days_since_last >= avg_interval_days) and shelf life override (expiry within 7 days)
- Frequency reason takes priority when both rules match; each result has product_id, confidence, reason, avg_interval_days, last_purchased (ISO string), appearance_count

## Task Commits

Each task was committed atomically:

1. **Task 1: Add score_confidence() static method** - `acecd9f` (feat)
2. **Task 2: Add predict() static method** - included in `acecd9f` (both methods added in same edit, committed together)

**Plan metadata:** pending (docs commit)

## Files Created/Modified

- `backend/app/models/prediction.py` - Added score_confidence() and predict() static methods, added timedelta import
- `backend/app/models/user.py` - Added `from __future__ import annotations` (Python 3.7.4 fix)
- `backend/app/models/basket.py` - Added `from __future__ import annotations`
- `backend/app/models/household.py` - Added `from __future__ import annotations`
- `backend/app/models/product.py` - Added `from __future__ import annotations`
- `backend/app/auth/tokens.py` - Added `from __future__ import annotations`

## Decisions Made

- `frequency` reason takes priority over `shelf_life` when both rules include the same product — ensures confidence scoring reflects behavioral pattern over expiry signal
- Direct MongoDB query for saved basket count inside predict() rather than Basket.count_by_household() — avoids importing Basket at module level and gets only `status: "saved"` count

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Added `from __future__ import annotations` to all models missing it**
- **Found during:** Task 1 (score_confidence verification)
- **Issue:** Python 3.7.4 does not support `dict | None` or `list[dict]` union syntax natively. Only prediction.py had the required `from __future__ import annotations`. All other model files (user.py, basket.py, household.py, product.py) and auth/tokens.py were failing with `TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'` on import.
- **Fix:** Added `from __future__ import annotations` as first line to user.py, basket.py, household.py, product.py, and auth/tokens.py
- **Files modified:** backend/app/models/user.py, basket.py, household.py, product.py, backend/app/auth/tokens.py
- **Verification:** All verify scripts passed after fix; `create_app()` boots successfully
- **Committed in:** acecd9f (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 Rule 1 - Bug)
**Impact on plan:** Essential fix — app could not import any module chain without it. No scope creep.

## Issues Encountered

- Python 3.7.4 local environment vs Python 3.10+ Docker target caused latent type hint incompatibility across 5 files. Fixed as Rule 1 bug since it blocked any verification.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- `Prediction.predict(household_id)` is ready for 05-03 API endpoint
- Returns `[]` for households with < 3 saved baskets (guard clause in place)
- Each predicted item carries: product_id, confidence, reason, avg_interval_days, last_purchased, appearance_count
- No blockers for 05-03

---
*Phase: 05-prediction-engine*
*Completed: 2026-04-24*
