from __future__ import annotations

from typing import Dict, List, Optional
from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo
from ..data.prices_seed import PRICES_SEED


class Price:
    COLLECTION = "prices"

    @staticmethod
    def collection():
        return mongo.db[Price.COLLECTION]

    @staticmethod
    def ensure_indexes() -> None:
        """
        Compound unique index on (product_id, chain) — one price per product per chain.
        Secondary index on chain alone — used by basket compare to fetch all prices for a chain.
        In v2 with branch_id, unique constraint becomes (product_id, chain, branch_id).
        """
        Price.collection().create_index(
            [("product_id", 1), ("chain", 1)], unique=True
        )
        # v2 extensibility: When branch-level pricing is added, change the unique index to:
        # Price.collection().create_index([("product_id", 1), ("chain", 1), ("branch_id", 1)], unique=True)
        # The 'chain' secondary index remains valid for any number of chains — no migration needed.
        Price.collection().create_index("chain")

    @staticmethod
    def seed() -> int:
        """
        Resolve product names -> ObjectId strings via products collection query,
        then insert price documents. Idempotent: skips if collection is non-empty.
        MUST be called AFTER Product.seed() — products collection must already exist.
        Returns number of documents inserted (0 if already seeded or no products found).
        """
        if Price.collection().count_documents({}) > 0:
            return 0

        products_map: Dict[str, str] = {}
        for doc in mongo.db["products"].find({}, {"_id": 1, "name": 1}):
            products_map[doc["name"]] = str(doc["_id"])

        now = datetime.now(timezone.utc)
        docs = []
        for entry in PRICES_SEED:
            pid = products_map.get(entry["name"])
            if pid is None:
                continue
            docs.append({
                "product_id": pid,
                "chain": entry["chain"],
                # v2: branch_id will be a branch identifier string (e.g., "store-42-tlv").
                # Chain-wide prices (v1 mock) use branch_id=None.
                # Branch-specific prices override chain-wide prices for a given branch.
                "branch_id": None,
                "price": entry["price"],
                # v2: promo_price is the sale price when a promotion is active.
                # The API uses promo_price if available (see prices.py _build_compare_response).
                # Real promo data comes from the IL supermarket XML price feeds.
                "promo_price": None,
                "updated_at": now,
            })

        if not docs:
            return 0

        result = Price.collection().insert_many(docs)
        return len(result.inserted_ids)

    @staticmethod
    def find_by_product_id(product_id: str) -> List[Dict]:
        """Return all price documents for a product across all chains, sorted by price ascending."""
        docs = list(Price.collection().find(
            {"product_id": product_id},
            sort=[("price", 1)]
        ))
        for doc in docs:
            doc["_id"] = str(doc["_id"])
        return docs

    @staticmethod
    def find_for_products(product_ids: List[str]) -> List[Dict]:
        """Batch-fetch all price documents for a list of product_id strings."""
        docs = list(Price.collection().find({"product_id": {"$in": product_ids}}))
        for doc in docs:
            doc["_id"] = str(doc["_id"])
        return docs
