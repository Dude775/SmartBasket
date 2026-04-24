# Roadmap: SmartBasket

## Overview

SmartBasket is built in 10 phases that progress from infrastructure to a working full-stack application. Phases 1-6 build the backend API layer (foundation, auth, catalog, baskets, predictions, price comparison), and phases 7-9 build the React frontend consuming those APIs. Phase 10 wires everything together and ships a production-ready Docker Compose deployment.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation** - Docker Compose, Flask skeleton, MongoDB connection, health endpoint
- [x] **Phase 2: Authentication** - Register/login endpoints, JWT, household model, bcrypt
- [x] **Phase 3: Product Catalog** - Product model, ~200 Hebrew seed data, search endpoint
- [x] **Phase 4: Basket Management** - CRUD baskets, 3 template sizes, basket history
- [x] **Phase 5: Prediction Engine** - Frequency analysis, shelf life override, confidence scoring, /api/predictions/*
- [x] **Phase 6: Price Comparison** - Mock prices for 3 chains, compare endpoints, v2-extensible architecture
- [ ] **Phase 7: Frontend Shell** - React+Vite+TS+Tailwind, RTL config, routing, auth screens
- [ ] **Phase 8: Frontend Basket UI** - Product search, add to basket, template selection, basket history view
- [ ] **Phase 9: Frontend Dashboard** - Predicted basket display, price comparison table, spending trend
- [ ] **Phase 10: Integration & Polish** - End-to-end wiring, error handling, .env.example, README, final docker-compose verification

---

## Phase Details

### Phase 1: Foundation
**Goal**: The project runs as a single `docker-compose up` with a healthy Flask backend connected to MongoDB.
**Depends on**: Nothing (first phase)
**Requirements**: INFRA-01, INFRA-02, INFRA-03
**Success Criteria** (what must be TRUE):
  1. `docker-compose up` starts all 3 services (backend:5000, frontend:3000, mongo:27017) without manual intervention
  2. `GET /api/health` returns `{"status": "ok"}` with HTTP 200
  3. Backend connects to MongoDB on startup; failed connection returns a clear error log, not a silent crash
  4. All config values (Mongo URI, JWT secret, ports) are read from `.env`; `.env.example` contains only placeholders
  5. All API errors return the unified JSON format `{"error": "...", "code": "..."}` — no raw stack traces exposed
**Plans**: 3 plans

Plans:
- [x] 01-01-PLAN.md — Docker Compose + service definitions (backend, frontend stub, mongo)
- [x] 01-02-PLAN.md — Flask app factory, Blueprint skeleton, PyMongo connection, /api/health endpoint
- [x] 01-03-PLAN.md — Unified JSON error handler, .env loading, .env.example

---

### Phase 2: Authentication
**Goal**: Users can register, log in, and join a shared household account using JWT.
**Depends on**: Phase 1
**Requirements**: AUTH-01, AUTH-02, AUTH-03, AUTH-04, AUTH-05
**Success Criteria** (what must be TRUE):
  1. `POST /api/auth/register` with email+password creates a user and returns a JWT
  2. `POST /api/auth/login` with valid credentials returns a JWT; invalid credentials return HTTP 401
  3. A protected endpoint returns HTTP 401 without a token and the correct payload with a valid token
  4. Two users can share a household_id; both can access household data
  5. Passwords stored as bcrypt hashes — plaintext never appears in the database
**Plans**: 3 plans

Plans:
- [ ] 02-01-PLAN.md — User model, Household model, bcrypt password hashing
- [ ] 02-02-PLAN.md — Register + login endpoints, PyJWT token generation/validation
- [ ] 02-03-PLAN.md — JWT @require_auth decorator, /api/auth/me, household join flow

---

### Phase 3: Product Catalog
**Goal**: ~200 Israeli grocery products are seeded in Hebrew on first run and searchable by name.
**Depends on**: Phase 1
**Requirements**: PROD-01, PROD-02, PROD-03, PROD-04
**Success Criteria** (what must be TRUE):
  1. Running `docker-compose up` on a fresh database seeds at least 200 products automatically without manual commands
  2. `GET /api/products?q=חלב` returns matching products with Hebrew names, categories, and shelf life data
  3. Every product has `category`, `sub_category`, and `avg_shelf_life_days` populated
  4. `GET /api/products/:id` returns a single product or HTTP 404 if not found
**Plans**: 3 plans

Plans:
- [x] 03-01-PLAN.md — Product model (PyMongo, static methods) + 200+ Hebrew products seed data file
- [x] 03-02-PLAN.md — Products Blueprint: GET /api/products (search/filter) + GET /api/products/:id
- [x] 03-03-PLAN.md — Seeder integration in create_app() startup (idempotent, runs only if collection empty)

---

### Phase 4: Basket Management
**Goal**: Users can create, edit, save, and review full basket history for their household.
**Depends on**: Phase 2, Phase 3
**Requirements**: BSKT-01, BSKT-02, BSKT-03, BSKT-04, BSKT-05, BSKT-06
**Success Criteria** (what must be TRUE):
  1. `POST /api/baskets` creates a basket with items (product_id + quantity); returns basket with timestamp
  2. `GET /api/baskets` returns all past baskets for the household, sorted newest-first
  3. `GET /api/baskets/:id` returns full detail of a single basket including all items
  4. Template baskets (couple/small family/large family) are returned by a dedicated endpoint with pre-filled items
  5. A basket can be updated (add/remove/change quantity) before being saved; saved baskets are immutable
  6. Deleting a basket removes it from history; household history reflects the change immediately
**Plans**: 3 plans

Plans:
- [x] 04-01-PLAN.md — Basket model + CRUD endpoints (POST, GET list, GET detail, DELETE) + Basket.ensure_indexes()
- [x] 04-02-PLAN.md — Template basket seed data (3 sizes) + GET /api/baskets/templates endpoint
- [x] 04-03-PLAN.md — Draft basket lifecycle: update_item, remove_item, save_draft + 3 edit routes

---

### Phase 5: Prediction Engine
**Goal**: After 3+ saved baskets, the system generates a predicted next basket with confidence scores and purchase insights.
**Depends on**: Phase 4
**Requirements**: PRED-01, PRED-02, PRED-03, PRED-04, PRED-05, PRED-06
**Success Criteria** (what must be TRUE):
  1. `GET /api/predictions/next` returns an empty state message if household has fewer than 3 saved baskets
  2. With 3+ baskets, the endpoint returns predicted items with `confidence` field (high/medium/low) for each
  3. Frequency analysis correctly identifies items bought every N days and predicts them if N days have passed
  4. Shelf life override includes an item if `(last_purchase_date + avg_shelf_life_days) <= today + 7`
  5. `GET /api/predictions/insights` returns per-product purchase frequency strings (e.g. "you buy milk every 6 days")
  6. User can accept the predicted basket (saves it as a new basket) via `POST /api/baskets` with predicted items
**Plans**: 3 plans

Plans:
- [x] 05-01-PLAN.md — Frequency analysis: Prediction model with get_purchase_history() and compute_frequency()
- [x] 05-02-PLAN.md — Shelf life override + confidence scoring: predict() and score_confidence() methods
- [x] 05-03-PLAN.md — API layer: GET /api/predictions/next + GET /api/predictions/insights + wiring

---

### Phase 6: Price Comparison
**Goal**: Mock prices for 3 chains are loaded and the API can compare full basket cost and per-item cheapest chain.
**Depends on**: Phase 3
**Requirements**: PRICE-01, PRICE-02, PRICE-03, PRICE-04, PRICE-05
**Success Criteria** (what must be TRUE):
  1. Mock price data for Shufersal, Rami Levy, and Osher Ad loads from seed files on startup (idempotent)
  2. `GET /api/prices/compare?basket_id=...` returns total basket cost per chain and highlights the cheapest chain
  3. `GET /api/prices/product/:id` returns the price of a single product at each of the 3 chains
  4. The Price model schema supports `chain`, `branch_id`, `price`, `promo_price`, `updated_at` — ready for 49 chains without schema changes
  5. Cheapest chain determination is correct: the chain with the lowest total for the full basket is marked `cheapest: true`
**Plans**: 3 plans

Plans:
- [x] 06-01-PLAN.md — Price model (PyMongo), mock price seeder for 3 chains (600 documents)
- [x] 06-02-PLAN.md — GET /api/prices/compare (basket-level, auth) + GET /api/prices/product/:id (no auth)
- [x] 06-03-PLAN.md — Cheapest chain hardening, edge case guards, v2 extensibility comments, end-to-end verification

---

### Phase 7: Frontend Shell
**Goal**: The React application runs, renders Hebrew RTL layout, handles routing, and the auth screens are functional.
**Depends on**: Phase 2
**Requirements**: AUTH-01, AUTH-02, AUTH-03 (UI implementation)
**Success Criteria** (what must be TRUE):
  1. `docker-compose up` serves the React app at http://localhost:3000 with Vite hot reload working
  2. The register page submits to `POST /api/auth/register` and stores the returned JWT in localStorage
  3. The login page submits to `POST /api/auth/login`; invalid credentials show a Hebrew error message
  4. All text renders right-to-left; Hebrew characters display correctly throughout the shell
  5. Navigating to a protected route while unauthenticated redirects to the login page
**Plans**: 3 plans

Plans:
- [ ] 07-01-PLAN.md — Vite+React+TS+Tailwind scaffold, RTL config, Dockerfile+docker-compose update
- [ ] 07-02-PLAN.md — React Router v6, AuthContext, ProtectedRoute, RTL Layout shell
- [ ] 07-03-PLAN.md — Register + Login pages, axios API client with JWT injection

---

### Phase 8: Frontend Basket UI
**Goal**: Users can search products, build a basket from scratch or from a template, and browse their full basket history.
**Depends on**: Phase 7, Phase 4, Phase 3
**Requirements**: BSKT-01, BSKT-02, BSKT-03, BSKT-04, BSKT-05, BSKT-06 (UI implementation), PROD-02 (UI)
**Success Criteria** (what must be TRUE):
  1. The product search input returns live results in Hebrew as the user types (debounced API call)
  2. User can add a product to the current basket, change quantity, and remove it before saving
  3. Selecting a template (couple / small family / large family) pre-fills the basket with the correct items
  4. Saving the basket navigates to the basket history page and shows the new basket at the top of the list
  5. Clicking a past basket opens a detail view showing all items, quantities, and the timestamp
**Plans**: 3 plans

Plans:
- [ ] 08-01: Product search component + basket builder state management
- [ ] 08-02: Template selection UI + basket editing (add/remove/quantity)
- [ ] 08-03: Basket history list view + basket detail view

---

### Phase 9: Frontend Dashboard
**Goal**: The dashboard displays the predicted basket, price comparison across 3 chains, and spending trend.
**Depends on**: Phase 8, Phase 5, Phase 6
**Requirements**: DASH-01, DASH-02, DASH-03
**Success Criteria** (what must be TRUE):
  1. With fewer than 3 saved baskets, the dashboard shows a clear prompt ("save 3 baskets to unlock predictions") instead of predicted items
  2. With 3+ baskets, the predicted basket renders with each item showing its confidence badge (high/medium/low in Hebrew)
  3. The price comparison table shows total cost for Shufersal, Rami Levy, and Osher Ad side-by-side; the cheapest is highlighted
  4. The spending trend indicator shows up/down/stable arrow compared to the last 3 baskets with a Hebrew label
  5. User can accept the predicted basket directly from the dashboard, which saves it and refreshes history
**Plans**: 3 plans

Plans:
- [ ] 09-01: Predicted basket component with confidence badges
- [ ] 09-02: Price comparison table component (3-chain side-by-side, cheapest highlight)
- [ ] 09-03: Spending trend indicator + dashboard layout + accept-basket action

---

### Phase 10: Integration & Polish
**Goal**: All frontend and backend flows work end-to-end in Docker; the project is deployable from a fresh clone.
**Depends on**: Phase 9
**Requirements**: INFRA-01, INFRA-02, INFRA-03 (final verification)
**Success Criteria** (what must be TRUE):
  1. `git clone` + `cp .env.example .env` + `docker-compose up` gives a fully working app with no extra steps
  2. All API errors surface as readable Hebrew messages in the UI (no raw JSON blobs visible to users)
  3. The complete user journey works end-to-end: register → build basket → save 3 baskets → see predictions → compare prices
  4. `docker-compose down -v && docker-compose up` reseeds correctly and the app functions from a clean state
  5. README documents setup, environment variables, and the full API surface
**Plans**: 3 plans

Plans:
- [ ] 10-01: End-to-end manual test pass; fix any integration gaps between frontend API calls and backend responses
- [ ] 10-02: Error boundary components, Hebrew error messages, loading states throughout UI
- [ ] 10-03: .env.example finalisation, README.md, docker-compose healthchecks and depends_on ordering

---

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation | 3/3 | Complete | 2026-04-24 |
| 2. Authentication | 3/3 | Complete | 2026-04-24 |
| 3. Product Catalog | 3/3 | Complete | 2026-04-24 |
| 4. Basket Management | 3/3 | Complete | 2026-04-24 |
| 5. Prediction Engine | 3/3 | Complete | 2026-04-24 |
| 6. Price Comparison | 3/3 | Complete | 2026-04-24 |
| 7. Frontend Shell | 0/3 | Not started | - |
| 8. Frontend Basket UI | 0/3 | Not started | - |
| 9. Frontend Dashboard | 0/3 | Not started | - |
| 10. Integration & Polish | 0/3 | Not started | - |

---
*Roadmap created: 2026-04-24*
*Last updated: 2026-04-24 — Phase 6 complete (3/3 plans done)*
