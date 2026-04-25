from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from ..extensions import mongo


class Prediction:
    """
    Prediction model — reads from baskets collection to compute purchase frequency.
    No own collection; indexes are managed by Basket model.
    """

    @staticmethod
    def get_purchase_history(household_id: str) -> List[Dict]:
        """
        Aggregate saved basket history into per-product purchase data.

        Returns a list of dicts (one per product that appears in at least 1 saved basket):
        {
            "product_id": str,
            "appearance_count": int,
            "last_purchased": datetime,   # UTC datetime
            "first_purchased": datetime,  # UTC datetime
            "appearances": list[datetime] # sorted ascending
        }
        """
        cursor = (
            mongo.db["baskets"]
            .find({"household_id": household_id, "status": "saved"})
            .sort("saved_at", 1)
        )

        # Build product_id -> list of saved_at datetimes and quantities
        product_dates: Dict[str, List[datetime]] = {}
        product_quantities: Dict[str, List[int]] = {}
        for doc in cursor:
            saved_at = doc.get("saved_at")
            if saved_at is None:
                continue
            for item in doc.get("items", []):
                pid = item.get("product_id")
                if not pid:
                    continue
                if pid not in product_dates:
                    product_dates[pid] = []
                    product_quantities[pid] = []
                product_dates[pid].append(saved_at)
                product_quantities[pid].append(item.get("quantity", 1))

        results = []
        for product_id, dates in product_dates.items():
            appearances = sorted(dates)
            quantities = product_quantities[product_id]
            avg_qty = max(1, round(sum(quantities) / len(quantities)))
            results.append(
                {
                    "product_id": product_id,
                    "appearance_count": len(appearances),
                    "last_purchased": appearances[-1],
                    "first_purchased": appearances[0],
                    "appearances": appearances,
                    "avg_quantity": avg_qty,
                }
            )

        return results

    @staticmethod
    def compute_frequency(history: List[Dict]) -> List[Dict]:
        """
        Compute avg_interval_days for each product from get_purchase_history() output.

        Input: list of per-product dicts with 'appearances' and 'appearance_count' fields.
        Output: new list with 'avg_interval_days' added and 'appearances' removed.

        avg_interval_days is None when appearance_count == 1 (insufficient data).
        """
        results = []
        for entry in history:
            appearances = entry["appearances"]
            appearance_count = entry["appearance_count"]

            if appearance_count < 2:
                avg_interval_days = None
            else:
                intervals = [
                    (appearances[i + 1] - appearances[i]).days
                    for i in range(len(appearances) - 1)
                ]
                avg_interval_days = round(sum(intervals) / len(intervals), 1)

            results.append(
                {
                    "product_id": entry["product_id"],
                    "appearance_count": appearance_count,
                    "last_purchased": entry["last_purchased"],
                    "first_purchased": entry["first_purchased"],
                    "avg_interval_days": avg_interval_days,
                    "avg_quantity": entry.get("avg_quantity", 1),
                }
            )

        return results

    @staticmethod
    def analyze(household_id: str) -> List[Dict]:
        """
        Convenience method: fetch purchase history and compute frequency in one call.
        """
        history = Prediction.get_purchase_history(household_id)
        return Prediction.compute_frequency(history)

    @staticmethod
    def score_confidence(appearance_count: int, avg_interval_days, reason: str) -> str:
        """
        Assign confidence level to a predicted item.

        - "high"   — appearance_count >= 5 AND avg_interval_days is not None
        - "medium" — appearance_count >= 3 AND avg_interval_days is not None
        - "low"    — anything else (1-2 appearances, or avg_interval_days is None)
        """
        if avg_interval_days is None:
            return "low"
        if appearance_count >= 5:
            return "high"
        if appearance_count >= 3:
            return "medium"
        return "low"

    @staticmethod
    def predict(household_id: str) -> List[Dict]:
        """
        Determine which products to include in the predicted basket.

        Rules:
        - Frequency rule: include if days_since_last >= avg_interval_days
        - Shelf life override: include if last_purchased + avg_shelf_life_days <= today + 7 days

        Returns [] if the household has fewer than 3 saved baskets.
        """
        from .product import Product

        # Step 1 — Minimum basket check (saved baskets only)
        saved_count = mongo.db["baskets"].count_documents(
            {"household_id": household_id, "status": "saved"}
        )
        if saved_count < 3:
            return []

        # Step 2 — Get frequency data
        frequency_data = Prediction.analyze(household_id)

        # Step 3 — Today's date (UTC naive, matching PyMongo's naive datetime returns)
        today = datetime.utcnow()

        results = []
        for entry in frequency_data:
            included = False
            reason = None

            # Rule A — Frequency rule
            if entry["avg_interval_days"] is not None:
                days_since_last = (today - entry["last_purchased"]).days
                if days_since_last >= entry["avg_interval_days"]:
                    included = True
                    reason = "frequency"

            # Rule B — Shelf life override (independent of Rule A)
            product = Product.find_by_id(entry["product_id"])
            if product is not None and product.get("avg_shelf_life_days"):
                shelf_life = product["avg_shelf_life_days"]
                expiry_predicted = entry["last_purchased"] + timedelta(days=shelf_life)
                lookahead = today + timedelta(days=7)
                if expiry_predicted <= lookahead:
                    if not included:
                        included = True
                        reason = "shelf_life"
                    # If already included by Rule A, keep reason = "frequency"

            if included:
                product_name = (product or {}).get("name") or entry["product_id"]
                confidence_pct = round(entry["appearance_count"] / saved_count * 100)
                results.append(
                    {
                        "product_id": entry["product_id"],
                        "product_name": product_name,
                        "confidence": Prediction.score_confidence(
                            entry["appearance_count"], entry["avg_interval_days"], reason
                        ),
                        "confidence_pct": confidence_pct,
                        "reason": reason,
                        "avg_interval_days": entry["avg_interval_days"],
                        "last_purchased": entry["last_purchased"].isoformat(),
                        "appearance_count": entry["appearance_count"],
                        "quantity": entry.get("avg_quantity", 1),
                    }
                )

        return results

    @staticmethod
    def ensure_indexes() -> None:
        pass  # Prediction reads from baskets collection — indexes managed by Basket model
