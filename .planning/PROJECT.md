# SmartBasket

## What This Is

SmartBasket is a full-stack web application for Israeli families that learns their grocery shopping patterns, predicts what they'll need for the coming week, and compares prices across all major supermarket chains in real-time. The family opens the app on Thursday, sees a ready-made shopping list with predicted items and price comparison per chain, and simply decides where to buy.

## Core Value

The prepared weekly list — prediction + price comparison together. Neither works without the other.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Family can view auto-generated weekly shopping list based on purchase history
- [ ] System predicts needed items based on purchase frequency, seasonality, and stock depletion signals
- [ ] Prices compared in real-time across all chains covered by the Israel Food Price Transparency Law API
- [ ] Receipt scanning: photo upload (OCR) + digital receipt file upload
- [ ] Manual input: add/remove/edit items in the predicted list
- [ ] Multiple family members can access and edit the same household list
- [ ] Price comparison shows total basket cost per supermarket chain
- [ ] Purchase history tracked per household

### Out of Scope

- Direct ordering / delivery integration — complexity, not core value
- Loyalty card / coupon management — v2
- Nutrition tracking — different product entirely
- Mobile native app — web-first, can add PWA later

## Context

- Israeli market: regulated food price transparency via law ("חוק שקיפות מחירי המזון") — all major chains expose a public XML/JSON API with product prices
- Research already done: see `מחקר 1 - Auto-Replenishment business models.md` and `מחקר 2 - Israel Food Price Transparency Law API.md` in project root
- Key chains to cover: Shufersal, Rami Levi, and all chains accessible via the API
- Household model: one account per family, multiple family members share access
- Prediction signals: purchase frequency + seasonality patterns + manual "ran out" signals

## Constraints

- **API**: Israel Food Price Transparency Law API — XML feeds, updated periodically (not real-time streaming)
- **Stack**: Python/FastAPI backend, Next.js frontend (per David's standard stack)
- **Deployment**: Docker-first, self-hosted
- **Data**: No hardcoded secrets, all credentials via environment variables

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Web app (not mobile) | Web-first is faster to build and use across all family devices | — Pending |
| OCR + digital receipts | Covers both paper receipts (common) and digital files | — Pending |
| Public price API (not scraping) | Legal, stable, mandated by law | — Pending |
| Household model (not individual) | Family shops together, list is shared | — Pending |

---
*Last updated: 2026-04-24 after initialization*
