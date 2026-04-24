# SmartBasket

## What This Is

SmartBasket is a full-stack web application for Israeli families that learns their grocery shopping patterns, predicts what they'll need next week, and compares prices across major supermarket chains. The primary value is time-saving: open the app, see a ready-made predicted basket, pick the cheapest chain.

## Core Value

Time saving — the smart auto-generated weekly list. Price comparison is secondary (bonus feature).

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] User can register and log in with email/password (JWT)
- [ ] Multiple family members share one household account (no roles, all equal)
- [ ] ~200 common Israeli grocery products auto-seeded with Hebrew names on first run
- [ ] User can search products and build a basket manually
- [ ] User can start from 3 template baskets (couple ~15, small family ~25, large family ~40)
- [ ] Every saved basket stored with timestamp; user sees full history
- [ ] System predicts next basket after 3+ saved baskets (rule-based: frequency + shelf life)
- [ ] Each predicted item shows a confidence score
- [ ] Mock prices for Shufersal, Rami Levy, Osher Ad; architecture supports 49 chains in v2
- [ ] Dashboard: predicted basket + price comparison + spending trend (up/down/stable)

### Out of Scope (v1)

- Receipt scanning (OCR / digital XML) — architecture must allow v2 addition
- Real price data from Israel Food Transparency Law XML — v2 only
- Push notifications — v2
- Ordering integration — v2
- Mobile native app — v2
- User roles / permissions — everyone in household is equal

## Context

- Israeli market: regulated food price transparency law mandates public XML feeds from all chains
  - 49 chains total; XML schemas differ per chain; encoding issues (UTF-8 vs Windows-1255)
  - Best open-source parsers: `OpenIsraeliSupermarkets` (Python, Kaggle daily dump)
  - See `מחקר 2 - Israel Food Price Transparency Law API.md` for full details
- v1 uses mock prices; schema designed to swap in real data in v2
- Product catalog: seeded data, ~200 products, Hebrew names, categories + sub-categories + avg shelf life
- Prediction engine: rule-based (NOT ML) — frequency analysis + shelf life override, kicks in after 3+ baskets

## Tech Stack (Final)

- **Backend**: Python 3.12 + Flask (Blueprints, unified JSON errors, PyMongo)
- **Frontend**: React + Vite + TypeScript + Tailwind CSS (RTL, Hebrew UI, mobile-first)
- **Database**: MongoDB 7 (via Docker)
- **Auth**: bcrypt + PyJWT
- **Infrastructure**: Docker Compose — 3 services: backend (5000), frontend (3000), mongo (27017)
- No Redis, no Celery, no message queues

## Data Models

- **User**: email, password_hash, family_size, preferred_chain, household_id
- **Product**: barcode, name (Hebrew), category, sub_category, unit, avg_shelf_life_days
- **Basket**: user_id, household_id, items[{product_id, quantity, unit_price, chain}], total_price, chain, created_at, is_template
- **Price**: product_id, chain, branch_id, price, promo_price, updated_at

## API Endpoints

```
POST   /api/auth/register
POST   /api/auth/login
GET    /api/products          (search/filter)
GET    /api/products/:id
CRUD   /api/baskets
GET    /api/predictions/next
GET    /api/predictions/insights
GET    /api/prices/compare    (basket across chains)
GET    /api/prices/product/:id
```

## Constraints

- **Secrets**: No hardcoded values — all via .env; .env.example has placeholders only
- **Docker-first**: All services run via Docker Compose
- **RTL**: UI is Hebrew-first, right-to-left layout
- **Simplicity**: No queues, no caches, no background workers in v1

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Flask (not FastAPI) | Simpler, matches team stack | — Pending |
| Rule-based prediction (not ML) | Fast to build, explainable, sufficient for v1 | — Pending |
| Mock prices in v1 | Decouples price data complexity; v2 swaps in real XML | — Pending |
| MongoDB (not PostgreSQL) | Flexible schema for product catalog + basket history | — Pending |
| Single household model (no roles) | Simplicity; family trust model | — Pending |

---
*Last updated: 2026-04-24 after full scope definition*
