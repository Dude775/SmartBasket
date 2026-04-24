---
phase: 05-prediction-engine
plan: 01
subsystem: database
tags: [pymongo, aggregation, frequency-analysis, prediction, python]

# Dependency graph
requires:
  - phase: 04-basket-management
    provides: baskets collection with saved/draft status and saved_at datetime field
provides:
  - Prediction.get_purchase_history() - per-product purchase history from saved baskets
  - Prediction.compute_frequency() - avg_interval_days calculation per product
  - Prediction.analyze() - convenience method chaining both
  - Prediction.ensure_indexes() - no-op stub ready for app startup wiring
affects:
  - 05-02 (confidence scorer reads frequency output)
  - app/__init__.py (ensure_indexes wiring)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Prediction model reads from existing collection (baskets) — no own collection"
    - "Static-method-only class pattern (same as Basket, User, Product models)"
    - "from __future__ import annotations + typing.List/Dict for Python 3.7 compatibility"

key-files:
  created:
    - backend/app/models/prediction.py
  modified: []

key-decisions:
  - "Prediction reads from baskets collection directly — no separate prediction collection needed at this stage"
  - "avg_interval_days returns None (not 0) for single-appearance products — avoids misleading zero interval"
  - "appearances list dropped from compute_frequency output — keeps output lean for API consumers"
  - "from __future__ import annotations used for Python 3.7 compat (existing environment is 3.7.4)"

patterns-established:
  - "Frequency analysis: query saved baskets -> group by product_id -> sort dates -> compute intervals"
  - "Python 3.7 compat: use from __future__ import annotations + typing module for type hints"

# Metrics
duration: 2min
completed: 2026-04-24
---

# Phase 5 Plan 01: Prediction Engine — Frequency Analysis Summary

**PyMongo aggregation over saved baskets produces per-product avg_interval_days using static Prediction class — no new collection needed**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-04-24T15:15:31Z
- **Completed:** 2026-04-24T15:17:05Z
- **Tasks:** 2 (combined into 1 commit)
- **Files modified:** 1

## Accomplishments

- `Prediction.get_purchase_history(household_id)` queries baskets collection for saved baskets, groups items by product_id, returns per-product date lists with first/last/count
- `Prediction.compute_frequency(history)` computes avg_interval_days as float rounded to 1 decimal (or None for single appearances)
- `Prediction.analyze(household_id)` chains both methods for single-call usage
- `Prediction.ensure_indexes()` no-op stub ready for wiring in app/__init__.py

## Task Commits

Each task was committed atomically:

1. **Task 1+2: Prediction model with get_purchase_history() and compute_frequency()** - `b50e07d` (feat)

**Plan metadata:** (docs commit follows)

## Files Created/Modified

- `backend/app/models/prediction.py` - Prediction model with frequency analysis static methods

## Decisions Made

- `avg_interval_days` returns `None` (not `0`) for products with only 1 appearance — prevents confidence scorer from treating zero as "just bought today" signal
- `appearances` list is dropped from `compute_frequency()` output — downstream consumers only need the scalar, not the raw date list
- Used `from __future__ import annotations` + `typing.List/Dict` instead of PEP 585 generics — existing Python environment is 3.7.4 which does not support subscripted builtins at runtime

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Python 3.7 compatibility for type hint syntax**
- **Found during:** Task 1 (first import verification)
- **Issue:** Plan used `list[dict]` and `dict[str, list[datetime]]` syntax which requires Python 3.9+; environment is Python 3.7.4
- **Fix:** Added `from __future__ import annotations` and replaced runtime generics with `typing.List`, `typing.Dict`
- **Files modified:** backend/app/models/prediction.py
- **Verification:** Import succeeds, all assertions pass
- **Committed in:** b50e07d (task commit)

---

**Total deviations:** 1 auto-fixed (1 blocking — Python version compat)
**Impact on plan:** Necessary fix for environment compatibility. No scope change.

## Issues Encountered

Python 3.7.4 in local environment does not support `list[dict]` or `dict[str, X]` generic syntax at runtime. Fixed with `from __future__ import annotations` + `typing` module imports. This same issue likely affects other model files but they import via Flask app context which may handle it differently.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- `Prediction.get_purchase_history()` and `Prediction.compute_frequency()` fully tested and ready
- `Prediction.analyze()` provides clean entry point for 05-02 confidence scorer
- `ensure_indexes()` stub ready to wire in `app/__init__.py` (same pattern as Basket, Product)
- 05-02 can immediately import `Prediction` and call `analyze(household_id)` to get frequency data

---
*Phase: 05-prediction-engine*
*Completed: 2026-04-24*
