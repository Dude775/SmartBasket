from __future__ import annotations

from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo
from ..data.products_seed import PRODUCTS_SEED


class Product:
    COLLECTION = "products"

    @staticmethod
    def collection():
        return mongo.db[Product.COLLECTION]

    @staticmethod
    def find_by_id(product_id: str) -> dict | None:
        """Return product document by ObjectId string, or None."""
        try:
            doc = Product.collection().find_one({"_id": ObjectId(product_id)})
        except Exception:
            return None
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def search(query: str = None, category: str = None, limit: int = 50, skip: int = 0) -> list[dict]:
        """
        Search products by name (regex, case-insensitive) and/or category.
        Returns list of product dicts with _id as string.
        """
        filter_doc = {}
        if query:
            filter_doc["name"] = {"$regex": query, "$options": "i"}
        if category:
            filter_doc["category"] = category

        cursor = Product.collection().find(filter_doc).skip(skip).limit(limit)
        results = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    @staticmethod
    def count(query: str = None, category: str = None) -> int:
        """Return total count matching the same filters as search()."""
        filter_doc = {}
        if query:
            filter_doc["name"] = {"$regex": query, "$options": "i"}
        if category:
            filter_doc["category"] = category
        return Product.collection().count_documents(filter_doc)

    @staticmethod
    def seed() -> int:
        """
        Insert PRODUCTS_SEED into collection ONLY if collection is empty.
        Idempotent: calling multiple times is safe.
        Returns number of documents inserted (0 if already seeded).
        """
        if Product.collection().count_documents({}) > 0:
            return 0

        now = datetime.now(timezone.utc)
        docs = []
        for p in PRODUCTS_SEED:
            doc = dict(p)
            doc["created_at"] = now
            docs.append(doc)

        result = Product.collection().insert_many(docs)
        return len(result.inserted_ids)

    @staticmethod
    def ensure_indexes() -> None:
        """
        Create index on 'name' for regex search performance.
        Also index 'category' for category-filter queries.
        Call once on app startup.
        """
        Product.collection().create_index("name")
        Product.collection().create_index("category")
