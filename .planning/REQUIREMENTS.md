# Requirements: SmartBasket

**Defined:** 2026-04-24
**Core Value:** Time saving — smart auto-generated weekly grocery list for Israeli families

## v1 Requirements

### Authentication & Households

- [x] **AUTH-01**: User can register with email and password
- [x] **AUTH-02**: User can log in and receive a JWT token
- [x] **AUTH-03**: User session persists via JWT (no re-login on refresh)
- [x] **AUTH-04**: Multiple family members can share one household account
- [x] **AUTH-05**: All household members have equal access (no roles/permissions)

### Product Catalog

- [ ] **PROD-01**: ~200 common Israeli grocery products auto-seeded on first run (Hebrew names, categories, shelf life)
- [ ] **PROD-02**: User can search products by name (Hebrew)
- [ ] **PROD-03**: Products organized by category and sub-category
- [ ] **PROD-04**: Each product has avg_shelf_life_days for prediction engine

### Basket Management

- [ ] **BSKT-01**: User can create a basket by searching and adding products with quantity
- [ ] **BSKT-02**: User can start from a template basket (couple ~15 items, small family ~25, large family ~40)
- [ ] **BSKT-03**: User can edit basket items (add, remove, change quantity) before saving
- [ ] **BSKT-04**: Saving a basket stores it with timestamp in household history
- [ ] **BSKT-05**: User can view full basket history (all past saved baskets)
- [ ] **BSKT-06**: User can view details of any past basket

### Prediction Engine

- [x] **PRED-01**: System generates a predicted next basket after household has 3+ saved baskets
- [x] **PRED-02**: Prediction based on purchase frequency (avg days between appearances) per product
- [x] **PRED-03**: Shelf life override: item predicted if (last purchase date + shelf life) <= today + 7 days
- [x] **PRED-04**: Each predicted item shows a confidence score (high/medium/low)
- [x] **PRED-05**: User can view predicted basket and accept/modify it
- [x] **PRED-06**: System shows prediction insights (e.g. "you buy milk every 6 days")

### Price Comparison

- [x] **PRICE-01**: Mock prices loaded for 3 chains: Shufersal, Rami Levy, Osher Ad
- [x] **PRICE-02**: Dashboard shows total basket cost per chain side-by-side
- [x] **PRICE-03**: Cheapest chain for current basket is highlighted
- [x] **PRICE-04**: Per-product price comparison shows cheapest chain per item
- [x] **PRICE-05**: Price data architecture supports adding all 49 chains in v2 without schema changes

### Dashboard

- [ ] **DASH-01**: Dashboard shows predicted basket (or prompt to save first basket if < 3)
- [ ] **DASH-02**: Dashboard shows price comparison across 3 chains
- [ ] **DASH-03**: Dashboard shows spending trend indicator (up/down/stable vs last 3 baskets)

### Infrastructure

- [x] **INFRA-01**: All 3 services run via single `docker-compose up`
- [x] **INFRA-02**: All config via environment variables (.env); .env.example has placeholders only
- [x] **INFRA-03**: Backend returns unified JSON error format across all endpoints

## v2 Requirements

### Real Price Data

- **PRICEX-01**: Ingest real XML price feeds from Israel Food Price Transparency Law (all 49 chains)
- **PRICEX-02**: Scheduled daily fetch + parse + normalize XML per chain
- **PRICEX-03**: Handle per-chain schema differences and encoding (UTF-8 / Windows-1255)
- **PRICEX-04**: Promotions XML ingestion (separate file per chain)

### Receipt Ingestion

- **RCPT-01**: User can upload photo of paper receipt → OCR extracts items
- **RCPT-02**: User can upload digital receipt file (XML/JSON from chain)
- **RCPT-03**: Extracted items mapped to product catalog; user confirms/corrects

### Notifications

- **NOTF-01**: Push notification when predicted item is likely running out
- **NOTF-02**: User can configure notification preferences

### Other

- **ORD-01**: Integration with supermarket websites for direct ordering
- **MOB-01**: Native mobile app (iOS/Android)

## Out of Scope

| Feature | Reason |
|---------|--------|
| Receipt scanning (OCR) | v2 only — architecture must support adding it |
| Real XML price feeds | v2 only — mock prices in v1 |
| User roles/permissions | Everyone in household is equal in v1 |
| Push notifications | v2 only |
| Ordering integration | Different product scope |
| Mobile native app | Web-first; PWA possible later |
| ML-based prediction | Rule-based is sufficient and faster to build |
| Redis / Celery / queues | Unnecessary complexity for v1 scale |

## Traceability

Note: Backend phases (1-6) implement the API layer. Frontend phases (7-9) implement the UI that consumes it.
Requirements with dual-phase assignments are delivered in the backend phase and surfaced in the frontend phase.

| Requirement | Backend Phase | Frontend Phase | Status |
|-------------|---------------|----------------|--------|
| INFRA-01 | Phase 1 — Foundation | Phase 10 — Integration & Polish (verification) | Complete |
| INFRA-02 | Phase 1 — Foundation | Phase 10 — Integration & Polish (verification) | Complete |
| INFRA-03 | Phase 1 — Foundation | Phase 10 — Integration & Polish (verification) | Complete |
| AUTH-01 | Phase 2 — Authentication | Phase 7 — Frontend Shell | Complete |
| AUTH-02 | Phase 2 — Authentication | Phase 7 — Frontend Shell | Complete |
| AUTH-03 | Phase 2 — Authentication | Phase 7 — Frontend Shell | Complete |
| AUTH-04 | Phase 2 — Authentication | Phase 7 — Frontend Shell | Complete |
| AUTH-05 | Phase 2 — Authentication | Phase 7 — Frontend Shell | Complete |
| PROD-01 | Phase 3 — Product Catalog | Phase 8 — Frontend Basket UI | Complete |
| PROD-02 | Phase 3 — Product Catalog | Phase 8 — Frontend Basket UI | Complete |
| PROD-03 | Phase 3 — Product Catalog | Phase 8 — Frontend Basket UI | Complete |
| PROD-04 | Phase 3 — Product Catalog | Phase 5 — Prediction Engine | Complete |
| BSKT-01 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| BSKT-02 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| BSKT-03 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| BSKT-04 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| BSKT-05 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| BSKT-06 | Phase 4 — Basket Management | Phase 8 — Frontend Basket UI | Complete |
| PRED-01 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRED-02 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRED-03 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRED-04 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRED-05 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRED-06 | Phase 5 — Prediction Engine | Phase 9 — Frontend Dashboard | Complete |
| PRICE-01 | Phase 6 — Price Comparison | Phase 9 — Frontend Dashboard | Complete |
| PRICE-02 | Phase 6 — Price Comparison | Phase 9 — Frontend Dashboard | Complete |
| PRICE-03 | Phase 6 — Price Comparison | Phase 9 — Frontend Dashboard | Complete |
| PRICE-04 | Phase 6 — Price Comparison | Phase 9 — Frontend Dashboard | Complete |
| PRICE-05 | Phase 6 — Price Comparison | Phase 9 — Frontend Dashboard | Complete |
| DASH-01 | Phase 5 + Phase 6 (API) | Phase 9 — Frontend Dashboard | Pending |
| DASH-02 | Phase 6 — Price Comparison (API) | Phase 9 — Frontend Dashboard | Pending |
| DASH-03 | Phase 4 + Phase 6 (API) | Phase 9 — Frontend Dashboard | Pending |

**Coverage:**
- v1 requirements: 28 total
- Mapped to phases: 28
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-24*
*Last updated: 2026-04-24 — Phase 3 complete, PROD-01 through PROD-04 marked Complete*
