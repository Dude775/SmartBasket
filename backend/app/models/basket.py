from __future__ import annotations

from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo


class Basket:
    COLLECTION = "baskets"

    @staticmethod
    def collection():
        return mongo.db[Basket.COLLECTION]

    @staticmethod
    def create(household_id: str, items: list[dict], save: bool = True) -> dict:
        """
        Create a basket for a household.
        items: list of {"product_id": str, "quantity": int}
        save=True -> status="saved"; save=False -> status="draft"
        """
        for item in items:
            pid = item.get("product_id")
            qty = item.get("quantity")
            if not isinstance(pid, str) or not pid:
                raise ValueError("Each item requires product_id (str) and quantity (int >= 1)")
            if not isinstance(qty, int) or qty < 1:
                raise ValueError("Each item requires product_id (str) and quantity (int >= 1)")

        if save:
            status = "saved"
            saved_at = datetime.now(timezone.utc)
        else:
            status = "draft"
            saved_at = None

        doc = {
            "household_id": household_id,
            "items": items,
            "saved_at": saved_at,
            "status": status,
        }
        result = Basket.collection().insert_one(doc)
        doc["_id"] = str(result.inserted_id)
        return doc

    @staticmethod
    def find_by_household(household_id: str, limit: int = 50, skip: int = 0) -> list[dict]:
        """Return baskets for a household, sorted by saved_at descending."""
        cursor = (
            Basket.collection()
            .find({"household_id": household_id})
            .sort("saved_at", -1)
            .skip(skip)
            .limit(limit)
        )
        results = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    @staticmethod
    def count_by_household(household_id: str) -> int:
        return Basket.collection().count_documents({"household_id": household_id})

    @staticmethod
    def find_by_id(basket_id: str) -> dict | None:
        try:
            doc = Basket.collection().find_one({"_id": ObjectId(basket_id)})
        except Exception:
            return None
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def delete(basket_id: str, household_id: str) -> bool:
        try:
            result = Basket.collection().delete_one(
                {"_id": ObjectId(basket_id), "household_id": household_id}
            )
        except Exception:
            return False
        return result.deleted_count == 1

    @staticmethod
    def update_item(basket_id: str, household_id: str, product_id: str, quantity: int) -> dict | None:
        """
        Upsert an item in a draft basket.
        Raises ValueError on bad input or if basket is already saved.
        Returns None if basket not found.
        """
        if not isinstance(quantity, int) or quantity < 1:
            raise ValueError("quantity must be int >= 1")

        try:
            oid = ObjectId(basket_id)
            collection = Basket.collection()
            doc = collection.find_one({"_id": oid, "household_id": household_id})
            if doc is None:
                return None
            if doc["status"] == "saved":
                raise ValueError("Cannot edit a saved basket")
            items = doc.get("items", [])
            updated = False
            for item in items:
                if item["product_id"] == product_id:
                    item["quantity"] = quantity
                    updated = True
                    break
            if not updated:
                items.append({"product_id": product_id, "quantity": quantity})
            collection.update_one({"_id": oid}, {"$set": {"items": items}})
            doc["items"] = items
            doc["_id"] = str(doc["_id"])
            return doc
        except ValueError:
            raise
        except Exception:
            return None

    @staticmethod
    def remove_item(basket_id: str, household_id: str, product_id: str) -> dict | None:
        """
        Remove an item from a draft basket.
        Raises ValueError if basket is already saved.
        Returns None if basket not found.
        """
        try:
            oid = ObjectId(basket_id)
            collection = Basket.collection()
            doc = collection.find_one({"_id": oid, "household_id": household_id})
            if doc is None:
                return None
            if doc["status"] == "saved":
                raise ValueError("Cannot edit a saved basket")
            items = [item for item in doc.get("items", []) if item["product_id"] != product_id]
            collection.update_one({"_id": oid}, {"$set": {"items": items}})
            doc["items"] = items
            doc["_id"] = str(doc["_id"])
            return doc
        except ValueError:
            raise
        except Exception:
            return None

    @staticmethod
    def save_draft(basket_id: str, household_id: str) -> dict | None:
        """
        Promote a draft basket to saved status.
        Raises ValueError if already saved or basket is empty.
        Returns None if basket not found.
        """
        try:
            oid = ObjectId(basket_id)
            collection = Basket.collection()
            doc = collection.find_one({"_id": oid, "household_id": household_id})
            if doc is None:
                return None
            if doc["status"] == "saved":
                raise ValueError("Basket is already saved")
            if not doc.get("items"):
                raise ValueError("Cannot save an empty basket")
            saved_at = datetime.now(timezone.utc)
            collection.update_one(
                {"_id": oid},
                {"$set": {"status": "saved", "saved_at": saved_at}},
            )
            doc["status"] = "saved"
            doc["saved_at"] = saved_at
            doc["_id"] = str(doc["_id"])
            return doc
        except ValueError:
            raise
        except Exception:
            return None

    @staticmethod
    def ensure_indexes() -> None:
        Basket.collection().create_index("household_id")
        Basket.collection().create_index([("household_id", 1), ("saved_at", -1)])
        Basket.collection().create_index("status")
