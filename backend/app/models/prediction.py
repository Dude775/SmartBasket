from __future__ import annotations

from datetime import datetime, timezone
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

        # Build product_id -> list of saved_at datetimes
        product_dates: Dict[str, List[datetime]] = {}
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
                product_dates[pid].append(saved_at)

        results = []
        for product_id, dates in product_dates.items():
            appearances = sorted(dates)
            results.append(
                {
                    "product_id": product_id,
                    "appearance_count": len(appearances),
                    "last_purchased": appearances[-1],
                    "first_purchased": appearances[0],
                    "appearances": appearances,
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
    def ensure_indexes() -> None:
        pass  # Prediction reads from baskets collection — indexes managed by Basket model
