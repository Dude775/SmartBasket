from __future__ import annotations

import jwt
from datetime import datetime, timedelta, timezone
from flask import current_app


def generate_token(user_id: str, household_id: str | None = None) -> str:
    """
    Generate a signed JWT for the given user.
    Payload: sub (user_id), household (household_id), iat, exp (7 days).
    Signed with JWT_SECRET from app config using HS256.
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "household": household_id,
        "iat": now,
        "exp": now + timedelta(days=7),
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm="HS256"
    )
    # PyJWT >= 2.x returns str directly
    return token if isinstance(token, str) else token.decode("utf-8")


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT.
    Returns payload dict on success.
    Raises jwt.ExpiredSignatureError if expired.
    Raises jwt.InvalidTokenError if invalid.
    """
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET"],
        algorithms=["HS256"]
    )
