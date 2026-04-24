import jwt
from functools import wraps
from flask import request, jsonify, g
from .tokens import decode_token
from ..models.user import User


def require_auth(f):
    """
    Decorator that validates Bearer JWT and injects g.current_user.

    Usage:
        @api_bp.route("/protected", methods=["GET"])
        @require_auth
        def protected_route():
            user = g.current_user  # dict with _id, email, household_id, ...
            return jsonify({"user_id": user["_id"]})

    Returns 401 JSON on:
      - Missing Authorization header
      - Malformed header (not "Bearer <token>")
      - Expired token (jwt.ExpiredSignatureError)
      - Invalid token (jwt.InvalidTokenError)
      - User not found in database
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization header required", "code": "UNAUTHORIZED"}), 401

        token = auth_header[len("Bearer "):]

        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired", "code": "TOKEN_EXPIRED"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token", "code": "UNAUTHORIZED"}), 401

        user = User.find_by_id(payload["sub"])
        if user is None:
            return jsonify({"error": "User not found", "code": "UNAUTHORIZED"}), 401

        g.current_user = user
        return f(*args, **kwargs)

    return decorated
