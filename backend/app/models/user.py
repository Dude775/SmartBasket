from __future__ import annotations

import bcrypt
from bson import ObjectId
from datetime import datetime, timezone
from ..extensions import mongo


class User:
    COLLECTION = "users"

    @staticmethod
    def collection():
        return mongo.db[User.COLLECTION]

    @staticmethod
    def create(email: str, password: str, family_size: int = 1, preferred_chain: str = None) -> dict:
        if User.find_by_email(email):
            raise ValueError(f"Email already registered: {email}")
        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        doc = {
            "email": email.lower().strip(),
            "password_hash": password_hash,
            "family_size": family_size,
            "preferred_chain": preferred_chain,
            "household_id": None,
            "created_at": datetime.now(timezone.utc),
        }
        result = User.collection().insert_one(doc)
        doc["_id"] = str(result.inserted_id)
        return doc

    @staticmethod
    def find_by_email(email: str) -> dict | None:
        doc = User.collection().find_one({"email": email.lower().strip()})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def find_by_id(user_id: str) -> dict | None:
        try:
            doc = User.collection().find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    def verify_password(user: dict, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        )

    @staticmethod
    def set_household(user_id: str, household_id: str) -> None:
        User.collection().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"household_id": household_id}}
        )

    @staticmethod
    def ensure_indexes() -> None:
        User.collection().create_index("email", unique=True)
