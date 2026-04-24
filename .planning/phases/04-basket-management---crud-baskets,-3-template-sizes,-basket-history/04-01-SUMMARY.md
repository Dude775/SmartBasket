---
phase: 04-basket-management
plan: "01"
subsystem: api
tags: [flask, mongodb, pymongo, basket, crud, bson]

# Dependency graph
requires:
  - phase: 03-product-catalog
    provides: Product model pattern and ensure_indexes() startup convention
  - phase: 02-authentication
    provides: require_auth decorator and g.current_user pattern
provides:
  - Basket MongoDB model with create/find/update/delete/save_draft methods
  - 7 REST endpoints for basket CRUD under /api/baskets
  - Household-scoped basket access (403 on cross-household access)
  - Draft vs saved basket lifecycle (draft editable, saved immutable)
affects:
  - 04-02-template-sizes (depends on Basket.create() and Basket model)
  - 04-03-basket-history (depends on Basket.find_by_household() and status field)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Basket status lifecycle: draft (editable) -> saved (immutable)"
    - "Household-scoped resource ownership enforced at API layer"
    - "ObjectId conversion wrapped in try/except returning None/False on failure"

key-files:
  created:
    - backend/app/models/basket.py
    - backend/app/api/baskets.py
  modified:
    - backend/app/api/__init__.py
    - backend/app/__init__.py

key-decisions:
  - "Two-status basket model: draft (mutable) and saved (immutable) - enforced at model layer"
  - "Household ID ownership checked at API layer via g.current_user, model layer ignores cross-household"
  - "update_item() upserts: adds new item if product_id not found, updates quantity if found"
  - "remove_item() uses Python list comprehension then $set (not $pull) for consistency with update_item()"

patterns-established:
  - "Basket CRUD: all routes @require_auth + household_id guard from g.current_user"
  - "ValueError from model layer mapped to 400/409 at API layer based on message content"
  - "ensure_indexes() called in MongoDB try block in create_app() after Product.ensure_indexes()"

# Metrics
duration: 8min
completed: 2026-04-24
---

# Phase 4 Plan 01: Basket Model + CRUD Endpoints Summary

**MongoDB Basket model with draft/saved lifecycle and 7 scoped REST endpoints: create, list, get, delete, upsert-item, remove-item, save-draft**

## Performance

- **Duration:** ~8 min
- **Started:** 2026-04-24T00:00:00Z
- **Completed:** 2026-04-24T00:08:00Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- Basket model with full CRUD: create(), find_by_household(), find_by_id(), delete(), update_item(), remove_item(), save_draft(), ensure_indexes()
- Draft/saved lifecycle enforced at model layer (ValueError on editing saved basket)
- 7 REST endpoints registered under /api/baskets with require_auth and household scoping
- Basket.ensure_indexes() wired into create_app() MongoDB startup block

## Task Commits

Each task was committed atomically:

1. **Task 1: Basket model with CRUD methods** - `e952346` (feat)
2. **Task 2: Basket API routes + wire into app** - `45b8f9e` (feat)

**Plan metadata:** (pending)

## Files Created/Modified

- `backend/app/models/basket.py` - Basket model with 9 static methods and MongoDB CRUD
- `backend/app/api/baskets.py` - 7 REST endpoints for basket management
- `backend/app/api/__init__.py` - Added `from . import baskets` registration line
- `backend/app/__init__.py` - Added Basket import and Basket.ensure_indexes() call

## Decisions Made

- Two-status model: `draft` (mutable, no saved_at) and `saved` (immutable, saved_at set). Enforced at model layer with ValueError.
- `update_item()` uses upsert semantics: if product_id already in items, updates quantity; if not found, appends new item.
- `remove_item()` uses Python list comprehension + `$set` (not MongoDB `$pull`) for consistency with update_item() pattern.
- Household ownership verified at API layer using `g.current_user["household_id"]`; model methods accept household_id as parameter for scoped delete/update.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

Local Python version is 3.7.4, which does not support `dict | None` type hint syntax (requires 3.10+). This syntax is already present throughout the codebase (user.py, household.py) from prior phases. The project runs in Docker with Python 3.11+, so this is not a production issue. Syntax validity was confirmed via `ast.parse()` which succeeded for both new files.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Basket model and all 7 endpoints ready
- Plans 04-02 (template sizes) and 04-03 (basket history) can build on Basket.create() and the status field
- Basket.find_by_household() with sort/skip/limit ready for history queries
- No blockers

---
*Phase: 04-basket-management*
*Completed: 2026-04-24*
