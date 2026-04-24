---
phase: 02-authentication
plan: 02
subsystem: auth-api
tags: [flask, jwt, pyjwt, register, login, blueprint, endpoints]
one-liner: "POST /api/auth/register and /api/auth/login endpoints with HS256 JWT generation via PyJWT"

dependency-graph:
  requires: [02-01]
  provides: [register-endpoint, login-endpoint, jwt-token-utility]
  affects: [02-03]

tech-stack:
  added: []
  patterns: [blueprint-route-registration, no-user-enumeration-on-login, jwt-7day-expiry]

key-files:
  created:
    - backend/app/auth/__init__.py
    - backend/app/auth/tokens.py
    - backend/app/api/auth.py
  modified:
    - backend/app/api/__init__.py

decisions:
  - "PyJWT already in requirements.txt (2.10.1) — no new dependency added"
  - "Token payload: sub=user_id, household=household_id, iat, exp (7 days) — household embedded for middleware reuse"
  - "Login returns same 401 for unknown email and wrong password — prevents user enumeration"
  - "generate_token/decode_token live in backend/app/auth/tokens.py — reusable by 02-03 middleware"
  - "register creates household automatically — new user always has a household from day 1"

metrics:
  duration: "~1 min"
  completed: "2026-04-24"
  tasks-completed: 2
  tasks-total: 2
---

# Phase 2 Plan 02: Register + Login + JWT Summary

**One-liner:** POST /api/auth/register and /api/auth/login endpoints with HS256 JWT generation via PyJWT

## What Was Built

### Task 1: JWT token utility (generate + decode)
- `backend/app/auth/__init__.py` — empty package init
- `backend/app/auth/tokens.py` — two functions:
  - `generate_token(user_id, household_id)` — builds payload with `sub`, `household`, `iat`, `exp` (7 days), signs with HS256 using `JWT_SECRET` from app config
  - `decode_token(token)` — validates and returns payload dict; raises `jwt.ExpiredSignatureError` or `jwt.InvalidTokenError` on failure
- PyJWT 2.10.1 was already present in `backend/requirements.txt` — no change needed

### Task 2: Register and login Blueprint routes
- `backend/app/api/auth.py` — two routes on `api_bp`:
  - `POST /api/auth/register` — validates email+password (min 8 chars), calls `User.create()`, creates `Household`, links via `User.set_household()`, returns 201+JWT
  - `POST /api/auth/login` — validates fields, calls `User.find_by_email()` + `User.verify_password()`, returns 200+JWT or 401 (no enumeration)
- `backend/app/api/__init__.py` — added `from . import auth` alongside existing `from . import health`

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Token utility in auth/tokens.py (not api/auth.py) | Reusable by 02-03 JWT middleware without circular imports |
| household embedded in JWT payload | Middleware in 02-03 can extract household_id without DB lookup on every request |
| Same 401 for unknown email and wrong password | Prevents user enumeration — security best practice |
| Auto-create household on register | Users always have a household from day 1; no orphan user state |
| PyJWT >= 2.x returns str directly | Guard `isinstance(token, str)` retained for forward compatibility |

## Deviations from Plan

None — plan executed exactly as written. PyJWT was already in requirements.txt from a prior setup, so no modification to that file was needed.

## Success Criteria Verification

- [x] `backend/app/auth/tokens.py` contains `generate_token()` and `decode_token()`
- [x] JWT payload has `sub` (user_id) and `household` (household_id) fields
- [x] PyJWT in `backend/requirements.txt` (2.10.1)
- [x] `POST /api/auth/register` route exists and returns 201 + JWT
- [x] `POST /api/auth/register` returns 409 for duplicate email (raised as ValueError by User.create)
- [x] `POST /api/auth/login` route exists and returns 200 + JWT
- [x] `POST /api/auth/login` returns 401 for wrong password (no enumeration)
- [x] `backend/app/api/__init__.py` imports auth module
- [x] Unified JSON error format throughout (`{"error": "...", "code": "..."}`)

## Next Phase Readiness

Plan 02-03 (JWT middleware / `require_auth` decorator) can now import `decode_token` from `backend/app/auth/tokens.py`. The auth endpoints are ready. No blockers.
