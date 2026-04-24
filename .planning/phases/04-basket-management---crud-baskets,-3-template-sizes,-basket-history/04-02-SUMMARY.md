---
phase: "04"
plan: "02"
subsystem: basket-templates
tags: [flask, seed-data, templates, api]

dependency-graph:
  requires: [04-01]
  provides: [basket-templates-seed, GET /api/baskets/templates]
  affects: [04-03, frontend-basket-creation]

tech-stack:
  added: []
  patterns: [static-seed-data-separate-from-model, route-order-matters-in-flask]

key-files:
  created:
    - backend/app/data/templates_seed.py
  modified:
    - backend/app/api/baskets.py

decisions:
  - "Items use product_name (not product_id) — templates are portable across DB instances; frontend resolves names via /api/products?q="
  - "Templates route registered before /baskets/<basket_id> — Flask route order prevents 'templates' being treated as ObjectId"
  - "No auth on GET /api/baskets/templates — static data, no household context needed"

metrics:
  duration: "~3 min"
  completed: "2026-04-24"
---

# Phase 4 Plan 02: Template Basket Seed Data + GET /api/baskets/templates Summary

**One-liner:** 3 static template baskets (couple/small_family/large_family) exposed via unauthenticated GET /api/baskets/templates using product_name references for DB-portability.

## What Was Built

### Task 1 — BASKET_TEMPLATES seed data
`backend/app/data/templates_seed.py` defines 3 template dicts:

| Template | id | Items |
|---|---|---|
| זוג | couple | 15 |
| משפחה קטנה | small_family | 25 |
| משפחה גדולה | large_family | 40 |

Each item: `{product_name: str, quantity: int}`. Names match exactly the values in PRODUCTS_SEED so the frontend can resolve them via search.

### Task 2 — GET /api/baskets/templates route
Added to `backend/app/api/baskets.py`:
- Import `BASKET_TEMPLATES` from the new seed file
- Route `GET /api/baskets/templates` returning `{"templates": [...]}` with 200
- Route placed **before** `GET /api/baskets/<basket_id>` to prevent Flask treating the literal string "templates" as a basket ObjectId

## Verification

Tested with Python 3.12.9 + Flask test client (MongoDB not available locally — runs in Docker):
```
Templates route OK: ['couple', 'small_family', 'large_family']
```

## Commits

| Hash | Message |
|---|---|
| c18700f | feat(04-02): add BASKET_TEMPLATES seed data (couple/small_family/large_family) |
| e2c9b71 | feat(04-02): add GET /api/baskets/templates route (no auth required) |

## Decisions Made

1. **product_name over product_id in templates:** Templates are static files that ship with code. ObjectIds differ per MongoDB instance. Using names means templates never break on fresh DB setup — frontend resolves via `/api/products?q=<name>`.
2. **Flask route order:** `/baskets/templates` must be registered before `/baskets/<basket_id>` because Flask matches routes in registration order. If reversed, "templates" would be passed as `basket_id` and fail ObjectId parsing.
3. **No authentication:** Templates are global catalog data, not household-specific. Adding auth would prevent non-logged-in users from previewing templates.

## Deviations from Plan

None — plan executed exactly as written.

## Next Phase Readiness

Ready for 04-03 (basket history / analytics). Templates are available; no blockers.
