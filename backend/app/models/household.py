from __future__ import annotations

import secrets
from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo


class Household:
    COLLECTION = "households"

    @staticmethod
    def collection():
        return mongo.db[Household.COLLECTION]

    @staticmethod
    def create(created_by_user_id: str) -> dict:
        household_code = secrets.token_urlsafe(6)
        doc = {
            "household_code": household_code,
            "created_by": created_by_user_id,
            "member_ids": [created_by_user_id],
            "created_at": datetime.now(timezone.utc),
        }
        result = Household.collection().insert_one(doc)
        doc["_id"] = str(result.inserted_id)
        return doc

    @staticmethod
    def find_by_id(household_id: str) -> dict | None:
        try:
            doc = Household.collection().find_one({"_id": ObjectId(household_id)})
        except Exception:
            return None
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def find_by_code(household_code: str) -> dict | None:
        doc = Household.collection().find_one({"household_code": household_code.strip()})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def add_member(household_id: str, user_id: str) -> None:
        Household.collection().update_one(
            {"_id": ObjectId(household_id)},
            {"$addToSet": {"member_ids": user_id}}
        )

    @staticmethod
    def ensure_indexes() -> None:
        Household.collection().create_index("household_code", unique=True)
