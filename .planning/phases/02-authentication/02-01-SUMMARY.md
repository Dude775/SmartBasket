---
phase: 02-authentication
plan: 01
subsystem: data-models
tags: [mongodb, bcrypt, pymongo, user-model, household-model, indexes]
one-liner: "User and Household PyMongo models with bcrypt hashing and unique index enforcement"

dependency-graph:
  requires: [01-03]
  provides: [user-model, household-model, bcrypt-auth, invite-code]
  affects: [02-02, 02-03]

tech-stack:
  added: [bcrypt==4.2.1]
  patterns: [raw-pymongo-collection-access, static-method-model-pattern, startup-index-enforcement]

key-files:
  created:
    - backend/app/models/__init__.py
    - backend/app/models/user.py
    - backend/app/models/household.py
  modified:
    - backend/app/__init__.py

decisions:
  - "No ORM — raw mongo.db collection access via extensions.mongo consistent with Phase 1"
  - "ensure_indexes() called inside try block with MongoDB ping — silently skipped if DB unavailable on startup"
  - "Password stored as bcrypt hash only — plaintext never touches the database"
  - "household_code generated with secrets.token_urlsafe(6) — 8 chars URL-safe, cryptographically random"
  - "_id always serialized to str before returning — no ObjectId leaks to callers"

metrics:
  duration: "~4 min"
  completed: "2026-04-24"
  tasks-completed: 2
  tasks-total: 2
---

# Phase 2 Plan 01: User and Household Models Summary

**One-liner:** User and Household PyMongo models with bcrypt hashing and unique index enforcement

## What Was Built

### Task 1: User model with bcrypt password hashing
- `backend/app/models/__init__.py` — empty package init
- `backend/app/models/user.py` — `User` class with static methods:
  - `create(email, password, family_size, preferred_chain)` — bcrypt-hashes password, inserts document, enforces unique email via ValueError
  - `find_by_email(email)` — case-insensitive lookup (lowercased before query)
  - `find_by_id(user_id)` — ObjectId-safe lookup with try/except
  - `verify_password(user, password)` — bcrypt.checkpw against stored hash
  - `set_household(user_id, household_id)` — $set update for household assignment
  - `ensure_indexes()` — unique index on `email`
- `backend/app/__init__.py` updated — imports User and Household, calls both `ensure_indexes()` inside the MongoDB ping try block

### Task 2: Household model with invite code
- `backend/app/models/household.py` — `Household` class with static methods:
  - `create(created_by_user_id)` — generates `household_code` via `secrets.token_urlsafe(6)`, inserts document
  - `find_by_id(household_id)` — ObjectId-safe lookup
  - `find_by_code(household_code)` — lookup by invite code (stripped)
  - `add_member(household_id, user_id)` — `$addToSet` update (idempotent)
  - `ensure_indexes()` — unique index on `household_code`

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Raw PyMongo (no ORM) | Consistent with Phase 1 extensions.py pattern; simpler for document DB |
| ensure_indexes inside try block | If MongoDB is unavailable on startup, app still starts (health endpoint reflects degraded state) |
| Plaintext password never stored | bcrypt.hashpw before insert — security non-negotiable |
| secrets.token_urlsafe(6) for invite codes | Cryptographically random, URL-safe, ~8 chars — low collision risk |
| _id serialized to str at model boundary | Prevents ObjectId leaks into API layer |

## Deviations from Plan

None — plan executed exactly as written. One bug proactively fixed: initial placement of `return app` inside `except` block would have caused blueprints to not be registered on MongoDB failure. Corrected to keep `ensure_indexes()` inside the `try` block without early return.

## Success Criteria Verification

- [x] `User.create()` hashes password with bcrypt — plaintext never in document
- [x] `User.verify_password()` uses bcrypt.checkpw — correct/incorrect validation works
- [x] `User.find_by_email()` returns None for non-existent email (find_one returns None)
- [x] `Household.create()` generates household_code via secrets.token_urlsafe
- [x] `Household.find_by_code()` retrieves household by invite code
- [x] No ORM imports — only raw mongo.db collection access
- [x] bcrypt==4.2.1 already present in backend/requirements.txt
- [x] backend/app/__init__.py calls both ensure_indexes() on startup

## Next Phase Readiness

Plan 02-02 (auth endpoints) can now import `User` and `Household` from `backend/app/models/`. The data layer is complete. No blockers.
