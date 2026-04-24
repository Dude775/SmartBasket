---
phase: 02-authentication
plan: 03
subsystem: auth
tags: [jwt, flask, decorator, middleware, bearer-token, household]

# Dependency graph
requires:
  - phase: 02-01
    provides: User model with find_by_id(), Household model with find_by_code() and add_member()
  - phase: 02-02
    provides: decode_token() in auth/tokens.py, api_bp Blueprint, register/login routes
provides:
  - "@require_auth decorator — single JWT middleware for all protected routes"
  - "GET /api/auth/me — returns authenticated user profile"
  - "POST /api/auth/join — links user to existing household via invite code"
affects:
  - all future phases (every protected route uses @require_auth)
  - 03-shopping-list
  - 04-price-engine
  - 05-frontend

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "@require_auth decorator pattern for protecting Flask routes"
    - "g.current_user injection — downstream handlers read from Flask g, never re-query DB"
    - "Bearer token extraction via auth_header[len('Bearer '):]"

key-files:
  created:
    - backend/app/auth/decorators.py
  modified:
    - backend/app/api/auth.py

key-decisions:
  - "Decorator validates token AND loads user in one step — downstream routes get full user dict, not just user_id"
  - "g.current_user is a dict (not model object) — consistent with MongoDB document pattern used throughout"
  - "join_household calls both Household.add_member() and User.set_household() to keep both sides of relation in sync"
  - "401 error codes differentiated: TOKEN_EXPIRED vs UNAUTHORIZED — allows client to handle refresh vs re-login"

patterns-established:
  - "Protected route pattern: @api_bp.route(...) then @require_auth, then def fn(): user = g.current_user"
  - "All auth errors return JSON with 'error' and 'code' fields"

# Metrics
duration: 4min
completed: 2026-04-24
---

# Phase 2 Plan 03: JWT Middleware and Household Join Summary

**@require_auth Flask decorator using PyJWT Bearer validation with g.current_user injection, plus /me profile and /join household routes completing the Phase 2 auth system**

## Performance

- **Duration:** ~4 min
- **Started:** 2026-04-24T00:00:00Z
- **Completed:** 2026-04-24T00:04:00Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Created `@require_auth` decorator that validates Bearer JWT, handles ExpiredSignatureError/InvalidTokenError, loads user from MongoDB, and injects into Flask `g`
- Added `GET /api/auth/me` — protected endpoint returning full user profile (id, email, household_id, family_size, preferred_chain)
- Added `POST /api/auth/join` — protected endpoint that validates household_code, calls `Household.find_by_code()`, links user to household via `Household.add_member()` and `User.set_household()`

## Task Commits

Each task was committed atomically:

1. **Task 1: @require_auth decorator** - `f145e95` (feat)
2. **Task 2: GET /api/auth/me and POST /api/auth/join routes** - `c4110b5` (feat)

**Plan metadata:** (docs commit follows)

## Files Created/Modified

- `backend/app/auth/decorators.py` - `require_auth` decorator: reads Bearer token, decodes JWT, loads user, injects g.current_user
- `backend/app/api/auth.py` - Added imports (g, require_auth) and two new protected routes (me, join_household)

## Decisions Made

- Decorator validates token AND loads user in one step so downstream routes get full user dict, not just user_id — avoids second DB round-trip in every route
- `g.current_user` is a plain dict (not a model object), consistent with MongoDB document pattern throughout the project
- `join_household` calls both `Household.add_member()` and `User.set_household()` to keep both sides of the relation synchronized
- 401 error codes differentiated: `TOKEN_EXPIRED` vs `UNAUTHORIZED` — allows client to distinguish "refresh token" from "re-login" flows

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Phase 2 Authentication is COMPLETE. All 3 plans delivered:
- 02-01: User model, Household model (MongoDB)
- 02-02: POST /auth/register, POST /auth/login, JWT token utilities
- 02-03: @require_auth decorator, GET /auth/me, POST /auth/join

Every future protected route uses `@require_auth` from `backend/app/auth/decorators.py`. Pattern is established and stable. Phase 3 (shopping list) can begin immediately.

---
*Phase: 02-authentication*
*Completed: 2026-04-24*
