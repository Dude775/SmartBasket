# Phase 06: Price Comparison - Research

**Researched:** 2026-04-24
**Domain:** Flask + PyMongo price model, comparison algorithm, mock seed data
**Confidence:** HIGH — all findings sourced directly from existing codebase

---

## Summary

Phase 6 adds a `Price` collection to MongoDB and two API endpoints for price comparison.
The codebase has a clear, repeatable pattern established across 5 prior phases: model class
with static methods and `seed()` / `ensure_indexes()`, seed data in `backend/app/data/`,
wired into `create_app()` inside the existing MongoDB try-block.

The price comparison algorithm is purely in-Python: load prices for all product_ids in a
basket, group by chain, sum totals, mark the chain with the lowest total as `cheapest: true`.
No aggregation pipeline complexity needed for v1 scale (3 chains, ~200 products).

Mock seed data must reference products by `product_id` (ObjectId string). Because prices are
seeded after products, the seeder must query the `products` collection to resolve names to IDs
at seed time. This is the only new pattern — all other patterns are direct copies of existing code.

**Primary recommendation:** Follow the Product model pattern exactly. The only novel logic is
(a) resolving product names to ObjectIds in the price seeder, and (b) the basket total
summation algorithm.

---

## Standard Stack

All libraries are already installed. No new dependencies required.

### Core (already in use)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| flask-pymongo | existing | MongoDB access via `mongo.db[collection]` | Project standard |
| bson | existing | `ObjectId` for `_id` handling | Project standard |
| Python 3.7.4 | locked | Runtime | Locked — use `from __future__ import annotations` + `typing.List/Dict` |

### No new packages needed

The entire phase is implementable with existing dependencies.

---

## Architecture Patterns

### Existing pattern: model class

Every model follows this exact structure:

```python
from __future__ import annotations
from typing import Dict, List, Optional
from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo

class Price:
    COLLECTION = "prices"

    @staticmethod
    def collection():
        return mongo.db[Price.COLLECTION]

    @staticmethod
    def seed() -> int:
        # Check empty, insert, return count
        ...

    @staticmethod
    def ensure_indexes() -> None:
        # compound index on (product_id, chain)
        ...
```

### Existing pattern: seeder wiring in create_app()

```python
# Inside the existing MongoDB try block in backend/app/__init__.py:
Price.ensure_indexes()
seeded = Price.seed()
if seeded:
    app.logger.info(f"Seeded {seeded} prices")
else:
    app.logger.info("Prices already seeded, skipping")
```

Import added at top of `__init__.py` alongside other model imports.

### Existing pattern: Blueprint route

```python
# backend/app/api/prices.py
from flask import request, jsonify
from . import api_bp
from ..models.price import Price
from ..models.basket import Basket

@api_bp.route("/prices/compare", methods=["GET"])
def compare_prices():
    basket_id = request.args.get("basket_id")
    ...

@api_bp.route("/prices/product/<product_id>", methods=["GET"])
def get_product_prices(product_id):
    ...
```

Registered in `backend/app/api/__init__.py`:
```python
from . import prices  # noqa: E402, F401
```

### Recommended project structure additions

```
backend/app/
├── models/
│   └── price.py          # NEW — Price model class
├── api/
│   └── prices.py         # NEW — /api/prices/* routes
└── data/
    └── prices_seed.py    # NEW — PRICES_SEED list (uses product names; seeder resolves to IDs)
```

### Anti-Patterns to Avoid

- **Do not store product_name in Price documents.** Store `product_id` (ObjectId string). Names live in the products collection. The seeder resolves name -> id at seed time.
- **Do not use MongoDB aggregation pipeline for the comparison.** Fetch prices in Python, do the math in Python. 3 chains * 200 products = trivial Python dict operations.
- **Do not create a separate collection per chain.** All prices in one `prices` collection, with `chain` as a field. This is the v2-extensibility requirement.
- **Do not make compare endpoint require auth.** Price data is not household-specific. Match the pattern of `/api/products` which has no `@require_auth`. The basket_id lookup may need auth if basket is household-private — see note below.

---

## Price Model Schema Design

### Document shape in `prices` collection

```python
{
    "_id": ObjectId,          # MongoDB auto
    "product_id": str,        # ObjectId string — FK to products._id
    "chain": str,             # "shufersal" | "rami_levy" | "osher_ad" (snake_case, extensible)
    "branch_id": None,        # str | None — None for chain-wide mock price; branch-specific in v2
    "price": float,           # regular price in ILS
    "promo_price": None,      # float | None — promotional price if active
    "updated_at": datetime,   # UTC datetime
}
```

### Why this schema supports 49 chains without changes (PRICE-05)

- `chain` is a string field — adding "mega", "victory", etc. requires zero schema changes
- `branch_id` is nullable — chain-wide prices use None; branch-specific prices use branch string
- Compound index on `(product_id, chain)` remains valid for any number of chains
- Querying a specific chain: `{"product_id": {"$in": ids}, "chain": "shufersal"}` — no migration needed

### Index strategy

```python
@staticmethod
def ensure_indexes() -> None:
    # Primary lookup pattern: all prices for a product across chains
    Price.collection().create_index([("product_id", 1), ("chain", 1)], unique=True)
    # Secondary lookup: all prices for a specific chain (used by basket compare)
    Price.collection().create_index("chain")
```

The compound `(product_id, chain)` unique index also enforces one price per product per chain
in mock data. In v2 with branch_id, the unique constraint becomes `(product_id, chain, branch_id)`.

---

## Mock Seed Data Design

### Which products to price

Price ALL products in the catalog (all ~200 products) for each of 3 chains. This ensures:
- Any basket a user creates will have prices for all items
- The comparison always returns complete totals, not partial

Pricing all 200 products × 3 chains = 600 documents. This is trivial for MongoDB.

### Seed data file format

`backend/app/data/prices_seed.py` stores prices by product name (portable across DB instances,
same pattern rationale as basket templates). The seeder resolves names to IDs at runtime:

```python
# backend/app/data/prices_seed.py
# Format: {"name": product_name, "chain": chain_id, "price": float}
# Seeder resolves 'name' -> product_id via products collection at seed time.

PRICES_SEED = [
    # ─── Shufersal ────────────────────────────────────────────────────────────
    {"name": "חלב תנובה 3%",      "chain": "shufersal", "price": 6.90},
    {"name": "חלב תנובה 3%",      "chain": "rami_levy",  "price": 5.90},
    {"name": "חלב תנובה 3%",      "chain": "osher_ad",   "price": 6.20},
    # ... all 200 products × 3 chains
]
```

### Chain identifiers (canonical strings)

| Chain Name (display) | chain field value |
|---------------------|-------------------|
| שופרסל / Shufersal  | `"shufersal"`     |
| רמי לוי / Rami Levy | `"rami_levy"`     |
| אושר עד / Osher Ad  | `"osher_ad"`      |

Snake_case, lowercase, no spaces. Consistent with how Python constants are named.

### Realistic mock price ranges (Israeli market, ILS)

| Category | Shufersal range | Rami Levy range | Osher Ad range |
|----------|----------------|----------------|----------------|
| Dairy (milk, yogurt) | 5.50-15.00 | 4.80-13.50 | 5.20-14.20 |
| Bread & baked | 6.00-18.00 | 5.50-16.00 | 5.80-17.00 |
| Meat & poultry (per kg) | 28-55 | 25-49 | 26-52 |
| Frozen | 12-35 | 10-30 | 11-32 |
| Beverages | 4-22 | 3.50-20 | 4-21 |
| Snacks & candy | 5-18 | 4.50-16 | 5-17 |
| Cleaning products | 8-25 | 7-22 | 7.50-23 |
| Dry goods (pasta, rice) | 5-12 | 4.50-11 | 5-11.50 |
| Personal care | 15-45 | 13-40 | 14-42 |

General pattern: Rami Levy slightly cheapest, Shufersal slightly most expensive, Osher Ad in the middle. This mirrors real Israeli market pricing circa 2024-2025.

### Seeder resolution logic in Price.seed()

```python
@staticmethod
def seed() -> int:
    if Price.collection().count_documents({}) > 0:
        return 0

    # Resolve product names to IDs
    products_map: Dict[str, str] = {}
    for doc in mongo.db["products"].find({}, {"_id": 1, "name": 1}):
        products_map[doc["name"]] = str(doc["_id"])

    now = datetime.now(timezone.utc)
    docs = []
    for entry in PRICES_SEED:
        pid = products_map.get(entry["name"])
        if pid is None:
            continue  # skip if product not found (defensive)
        docs.append({
            "product_id": pid,
            "chain": entry["chain"],
            "branch_id": None,
            "price": entry["price"],
            "promo_price": None,
            "updated_at": now,
        })

    if not docs:
        return 0

    result = Price.collection().insert_many(docs)
    return len(result.inserted_ids)
```

**Critical ordering:** `Price.seed()` must be called AFTER `Product.seed()` in `create_app()`. Products must exist before price seeder can resolve names.

---

## Comparison Algorithm

### Basket-level comparison (GET /api/prices/compare?basket_id=...)

```
Input: basket_id (query param)
Steps:
  1. Load basket document (Basket.find_by_id)
  2. Extract product_ids and quantities: [(pid, qty), ...]
  3. Fetch all price docs: Price.collection().find({"product_id": {"$in": [pids]}})
  4. Build price lookup: {(product_id, chain): price}
  5. For each chain, sum: quantity * price for each item where price exists
  6. Mark chain with lowest total as cheapest: true
  7. Build per-item rows showing price at each chain

Output shape:
{
  "basket_id": "...",
  "chains": [
    {
      "chain": "rami_levy",
      "display_name": "רמי לוי",
      "total": 142.50,
      "cheapest": true
    },
    {
      "chain": "shufersal",
      "display_name": "שופרסל",
      "total": 158.30,
      "cheapest": false
    },
    {
      "chain": "osher_ad",
      "display_name": "אושר עד",
      "total": 151.20,
      "cheapest": false
    }
  ],
  "items": [
    {
      "product_id": "...",
      "product_name": "חלב תנובה 3%",
      "quantity": 2,
      "prices": {
        "rami_levy": 5.90,
        "shufersal": 6.90,
        "osher_ad": 6.20
      },
      "cheapest_chain": "rami_levy"
    },
    ...
  ]
}
```

### Per-product comparison (GET /api/prices/product/:id)

```
Output shape:
{
  "product_id": "...",
  "product_name": "חלב תנובה 3%",
  "prices": [
    {"chain": "rami_levy",  "display_name": "רמי לוי",  "price": 5.90, "promo_price": null, "cheapest": true},
    {"chain": "osher_ad",   "display_name": "אושר עד",  "price": 6.20, "promo_price": null, "cheapest": false},
    {"chain": "shufersal",  "display_name": "שופרסל",   "price": 6.90, "promo_price": null, "cheapest": false}
  ]
}
```

Prices sorted ascending by `price` in response (cheapest first).

### Chain display name map

Needed at API layer to convert internal chain strings to Hebrew display names:

```python
CHAIN_DISPLAY_NAMES = {
    "shufersal": "שופרסל",
    "rami_levy": "רמי לוי",
    "osher_ad": "אושר עד",
}
```

This map lives in `prices.py` (API layer), not in the model. In v2 with 49 chains, this map
grows or is stored in a `chains` collection.

### Cheapest chain determination (PRICE-03, success criterion 5)

```python
# After computing totals per chain:
min_total = min(c["total"] for c in chains if c["total"] > 0)
for c in chains:
    c["cheapest"] = (c["total"] == min_total)
```

Edge case: if a chain is missing prices for some products, its total is computed from available
items only. For mock data (complete coverage), this is not an issue. For robustness, items
missing from a chain can be excluded from that chain's total or counted as 0 with a flag.
For v1 with complete mock data: compute total from available prices, no special handling needed.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| ObjectId validation | Custom regex | `try: ObjectId(id)` wrapped in `except Exception` | Existing pattern in Product.find_by_id and Basket.find_by_id |
| JSON error responses | Custom error format | Existing `register_error_handlers` + inline `jsonify({"error": ..., "code": ...})` | Established project pattern |
| Price rounding | `round(x, 10)` or Decimal | `round(total, 2)` on float sum | Mock data: floats are fine; v2 real data uses Decimal or stores as int (agoras) |

---

## Common Pitfalls

### Pitfall 1: Seeding prices before products exist

**What goes wrong:** Price seeder queries `products` collection to resolve names. If called before `Product.seed()`, `products_map` is empty and 0 prices are inserted. Subsequent runs skip seeding (collection not empty from partial insert... actually it IS empty so it retries but products still absent).

**Why it happens:** Wrong call order in `create_app()`.

**How to avoid:** In `create_app()`, always call `Product.seed()` then `Price.seed()`. The existing code already has `Product.seed()` — add `Price.seed()` directly after.

**Warning signs:** `Price.collection().count_documents({})` returns 0 after startup.

### Pitfall 2: basket_id not validated before lookup

**What goes wrong:** If `basket_id` is missing or not a valid ObjectId, `Basket.find_by_id()` returns None (it wraps ObjectId in try/except). API should return 400 for missing param, 404 for not found.

**How to avoid:** Check `if not basket_id` before calling `Basket.find_by_id()`. Return 400 with `{"error": "basket_id query param required", "code": "BAD_REQUEST"}`.

### Pitfall 3: Auth on compare endpoint

**What goes wrong:** The basket belongs to a household, but price data is global. If `@require_auth` is added, the endpoint breaks for anonymous users who shouldn't need auth just to see prices. However, the basket lookup requires knowing who owns it.

**Resolution:** The compare endpoint should be public (no `@require_auth`) but basket ownership is NOT enforced — any caller with a valid basket_id can get prices for it. This is acceptable for v1: basket IDs are ObjectId strings (not guessable), and price data is not sensitive.

Alternatively: add `@require_auth` and check household ownership (matching basket.py pattern). The roadmap says "GET /api/prices/compare" — check `baskets.py` for precedent: all basket endpoints use `@require_auth`. Follow that pattern for consistency.

**Recommended:** Use `@require_auth` on `/prices/compare` (basket is household-private). Keep `/prices/product/:id` without auth (product prices are global, like `/products/:id`).

### Pitfall 4: Float precision in total

**What goes wrong:** Summing floats (5.90 * 3) can produce 17.699999... in Python.

**How to avoid:** `round(total, 2)` before including in response. For mock data this is sufficient. In v2 with real XML data, store prices as integers (agoras) and convert for display.

### Pitfall 5: Missing product names in response

**What goes wrong:** `/prices/compare` items need `product_name` for the frontend. Fetching name for each item requires N product lookups.

**How to avoid:** Batch-fetch product names in one query: `Product.collection().find({"_id": {"$in": [ObjectId(pid) for pid in product_ids]}}, {"name": 1})`. Build a `{product_id: name}` dict before assembling response.

---

## Code Examples

### Price.find_by_product_id()

```python
# Source: derived from Product.find_by_id pattern
@staticmethod
def find_by_product_id(product_id: str) -> List[Dict]:
    """Return all price documents for a product across all chains."""
    docs = list(Price.collection().find({"product_id": product_id}))
    for doc in docs:
        doc["_id"] = str(doc["_id"])
    return docs
```

### Price.find_by_basket() — batch fetch for compare

```python
@staticmethod
def find_for_products(product_ids: List[str]) -> List[Dict]:
    """Return all price documents for a list of product_ids."""
    docs = list(Price.collection().find({"product_id": {"$in": product_ids}}))
    for doc in docs:
        doc["_id"] = str(doc["_id"])
    return docs
```

### Basket compare algorithm (API layer)

```python
CHAIN_DISPLAY_NAMES = {
    "shufersal": "שופרסל",
    "rami_levy": "רמי לוי",
    "osher_ad": "אושר עד",
}

def _build_compare(basket, price_docs):
    # Build lookup: {(product_id, chain): price}
    price_map = {}
    for p in price_docs:
        price_map[(p["product_id"], p["chain"])] = p.get("promo_price") or p["price"]

    chains_known = list(CHAIN_DISPLAY_NAMES.keys())
    totals = {c: 0.0 for c in chains_known}
    items_out = []

    for item in basket["items"]:
        pid = item["product_id"]
        qty = item["quantity"]
        item_prices = {}
        cheapest_chain = None
        cheapest_price = None

        for chain in chains_known:
            p = price_map.get((pid, chain))
            if p is not None:
                item_prices[chain] = p
                totals[chain] += p * qty
                if cheapest_price is None or p < cheapest_price:
                    cheapest_price = p
                    cheapest_chain = chain

        items_out.append({
            "product_id": pid,
            "quantity": qty,
            "prices": item_prices,
            "cheapest_chain": cheapest_chain,
        })

    # Round totals
    for c in chains_known:
        totals[c] = round(totals[c], 2)

    # Find cheapest chain overall
    min_total = min(totals.values()) if totals else 0
    chains_out = [
        {
            "chain": c,
            "display_name": CHAIN_DISPLAY_NAMES[c],
            "total": totals[c],
            "cheapest": (totals[c] == min_total and min_total > 0),
        }
        for c in chains_known
    ]

    return chains_out, items_out
```

### create_app() additions

```python
# Add to imports at top of backend/app/__init__.py:
from .models.price import Price

# Add inside the MongoDB try block, after existing index/seed calls:
Price.ensure_indexes()
seeded = Price.seed()
if seeded:
    app.logger.info(f"Seeded {seeded} prices into prices collection")
else:
    app.logger.info("Prices already seeded, skipping")
```

### api/__init__.py addition

```python
from . import prices  # noqa: E402, F401 — registers /prices routes
```

---

## State of the Art

No external libraries or new patterns needed. This phase is pure application logic on
the established codebase stack.

| Old Approach | Current Approach | Impact |
|--------------|------------------|--------|
| N/A (new feature) | Same PyMongo + Flask Blueprint pattern as phases 3-5 | Zero learning curve |

---

## Open Questions

1. **Auth on /prices/compare**
   - What we know: basket data is household-private; price data is global
   - What's unclear: should unauthenticated callers access basket totals?
   - Recommendation: Use `@require_auth` + household check on compare (basket private); no auth on `/prices/product/:id` (product prices public). This mirrors how baskets vs products work in existing code.

2. **Prices seed file size**
   - What we know: ~200 products × 3 chains = 600 price records to define in prices_seed.py
   - What's unclear: whether the planner wants all 200 in the seed file or a representative subset
   - Recommendation: Price all 200 products. Any unseeded product returns missing prices in compare response, which is confusing UX. Complete coverage is cleaner and 600 lines of static data is trivial.

3. **promo_price usage in v1**
   - What we know: schema supports promo_price (PRICE-05 extensibility)
   - What's unclear: should any mock products show a promo_price?
   - Recommendation: Set promo_price = None for all mock data. Schema is ready for v2.

---

## Sources

### Primary (HIGH confidence)

- `backend/app/models/product.py` — seed() and ensure_indexes() patterns replicated exactly
- `backend/app/__init__.py` — create_app() wiring pattern for seeder
- `backend/app/api/baskets.py` — route pattern, @require_auth usage, error response format
- `backend/app/api/products.py` — no-auth route pattern for product-level endpoints
- `backend/app/data/products_seed.py` — seed data file format
- `backend/app/data/templates_seed.py` — name-based seed data (portable, not id-based)
- `.planning/STATE.md` — Python 3.7.4 constraint, Flask decision, mock prices decision

### Secondary (MEDIUM confidence)

- Israeli supermarket pricing knowledge (training data, approximate ranges for ILS pricing)
  — Used only for mock price values, not for architecture decisions

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new libraries, all verified from existing code
- Architecture patterns: HIGH — direct copy of established model/api/seed patterns
- Seeder ordering constraint: HIGH — logical dependency, verified from create_app()
- Comparison algorithm: HIGH — pure Python dict math, no external dependencies
- Mock price values: MEDIUM — approximate Israeli market pricing, sufficient for mock data
- Auth decision on compare endpoint: MEDIUM — recommendation based on existing patterns, final call deferred to Open Questions

**Research date:** 2026-04-24
**Valid until:** 2026-06-24 (stable — no external dependencies, only internal codebase patterns)
