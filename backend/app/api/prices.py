from __future__ import annotations
from typing import Dict, List
from flask import request, jsonify, g
from bson import ObjectId
from . import api_bp
from ..models.price import Price
from ..models.basket import Basket
from ..models.product import Product
from ..auth.decorators import require_auth

# v2 extensibility: When adding more chains (up to 49 Israeli supermarkets),
# add entries to CHAIN_DISPLAY_NAMES and CHAINS_ORDER.
# Long-term: move to a 'chains' MongoDB collection with metadata (display_name, logo_url, etc.)
CHAIN_DISPLAY_NAMES: Dict[str, str] = {
    "shufersal": "שופרסל",
    "rami_levy":  "רמי לוי",
    "osher_ad":   "אושר עד",
    # v2: "mega": "מגה", "victory": "ויקטורי", "yohananof": "יוחננוף", ...
}

# v2 extensibility: CHAINS_ORDER controls response ordering.
CHAINS_ORDER: List[str] = ["shufersal", "rami_levy", "osher_ad"]


def _build_compare_response(basket: dict, price_docs: list) -> dict:
    """
    Pure function: given basket dict and list of price docs,
    compute per-chain totals, per-item prices, cheapest flags.
    """
    # Use promo_price when available (v2: real promotions from XML feeds).
    # In v1 mock data, promo_price is always None, so p["price"] is always used.
    price_map: Dict[tuple, float] = {}
    for p in price_docs:
        key = (p["product_id"], p["chain"])
        price_map[key] = p.get("promo_price") or p["price"]

    totals: Dict[str, float] = {c: 0.0 for c in CHAINS_ORDER}
    items_out = []

    product_ids = [item["product_id"] for item in basket.get("items", [])]
    names_map: Dict[str, str] = {}
    if product_ids:
        for doc in Product.collection().find(
            {"_id": {"$in": [ObjectId(pid) for pid in product_ids]}},
            {"name": 1}
        ):
            names_map[str(doc["_id"])] = doc["name"]

    for item in basket.get("items", []):
        pid = item["product_id"]
        qty = item.get("quantity", 1)
        item_prices: Dict[str, float] = {}
        cheapest_chain = None
        cheapest_price = None

        for chain in CHAINS_ORDER:
            p = price_map.get((pid, chain))
            if p is not None:
                item_prices[chain] = p
                totals[chain] += p * qty
                if cheapest_price is None or p < cheapest_price:
                    cheapest_price = p
                    cheapest_chain = chain

        # Products missing from prices collection contribute 0 to all chain totals.
        # In v1 (complete mock data), this should not occur.
        # In v2 (real XML data), prices may be missing for some chains/products.
        items_out.append({
            "product_id": pid,
            "product_name": names_map.get(pid, ""),
            "quantity": qty,
            "prices": item_prices,
            "cheapest_chain": cheapest_chain,
        })

    for c in CHAINS_ORDER:
        totals[c] = round(totals[c], 2)

    positive_totals = [totals[c] for c in CHAINS_ORDER if totals[c] > 0]
    min_total = min(positive_totals) if positive_totals else 0

    # If two chains tie on total, both are marked cheapest: true.
    # This is intentional — a true tie means either chain is equally cheap.
    chains_out = [
        {
            "chain": c,
            "display_name": CHAIN_DISPLAY_NAMES[c],
            "total": totals[c],
            "cheapest": (totals[c] == min_total and min_total > 0),
        }
        for c in CHAINS_ORDER
    ]

    return {
        "item_count": len(items_out),
        "chains": chains_out,
        "items": items_out,
    }


@api_bp.route("/prices/compare", methods=["GET"])
@require_auth
def compare_prices():
    """
    GET /api/prices/compare?basket_id=<ObjectId>
    Returns total basket cost per chain and per-item prices.
    Requires auth + household ownership check.
    """
    basket_id = request.args.get("basket_id")
    if not basket_id:
        return jsonify({"error": "basket_id query param required", "code": "BAD_REQUEST"}), 400

    basket = Basket.find_by_id(basket_id)
    if basket is None:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    household_id = g.current_user.get("household_id")
    if basket.get("household_id") != household_id:
        return jsonify({"error": "Access denied", "code": "FORBIDDEN"}), 403

    if not basket.get("items"):
        return jsonify({
            "basket_id": basket_id,
            "item_count": 0,
            "chains": [
                {"chain": c, "display_name": CHAIN_DISPLAY_NAMES[c], "total": 0.0, "cheapest": False}
                for c in CHAINS_ORDER
            ],
            "items": [],
        }), 200

    product_ids = [item["product_id"] for item in basket.get("items", [])]
    price_docs = Price.find_for_products(product_ids)

    result = _build_compare_response(basket, price_docs)
    result["basket_id"] = basket_id

    return jsonify(result), 200


@api_bp.route("/prices/product/<product_id>", methods=["GET"])
def get_product_prices(product_id: str):
    """
    GET /api/prices/product/<product_id>
    Returns price of a single product at each chain, sorted ascending by price.
    No auth required — product prices are global data.
    """
    try:
        ObjectId(product_id)
    except Exception:
        return jsonify({"error": "Invalid product_id", "code": "BAD_REQUEST"}), 400

    product = Product.find_by_id(product_id)
    if product is None:
        return jsonify({"error": "Product not found", "code": "NOT_FOUND"}), 404

    price_docs = Price.find_by_product_id(product_id)

    prices_values = [p["price"] for p in price_docs]
    min_price = min(prices_values) if prices_values else None

    prices_out = [
        {
            "chain": p["chain"],
            "display_name": CHAIN_DISPLAY_NAMES.get(p["chain"], p["chain"]),
            "price": p["price"],
            "promo_price": p.get("promo_price"),
            "cheapest": (p["price"] == min_price),
        }
        for p in price_docs
    ]

    return jsonify({
        "product_id": product_id,
        "product_name": product["name"],
        "prices": prices_out,
    }), 200
