from flask import request, jsonify, g
from . import api_bp
from ..models.user import User
from ..models.household import Household
from ..auth.tokens import generate_token
from ..auth.decorators import require_auth


@api_bp.route("/auth/register", methods=["POST"])
def register():
    """
    Register a new user and create a personal household.
    Request JSON: email (str, required), password (str, required, min 8 chars), family_size (int, optional)
    Returns 201 with JWT on success.
    Returns 400 if required fields missing or password too short.
    Returns 409 if email already registered.
    """
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")
    family_size = data.get("family_size", 1)

    if not email or not password:
        return jsonify({"error": "email and password are required", "code": "BAD_REQUEST"}), 400

    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters", "code": "BAD_REQUEST"}), 400

    try:
        user = User.create(email=email, password=password, family_size=family_size)
    except ValueError as e:
        return jsonify({"error": str(e), "code": "CONFLICT"}), 409

    household = Household.create(created_by_user_id=user["_id"])
    User.set_household(user["_id"], household["_id"])

    token = generate_token(user_id=user["_id"], household_id=household["_id"])

    return jsonify({
        "token": token,
        "user": {
            "id": user["_id"],
            "email": user["email"],
            "household_id": household["_id"],
        }
    }), 201


@api_bp.route("/auth/login", methods=["POST"])
def login():
    """
    Authenticate a user and return a JWT.
    Request JSON: email (str, required), password (str, required)
    Returns 200 with JWT on success.
    Returns 400 if fields missing.
    Returns 401 if email unknown or password wrong (same message for both — no user enumeration).
    """
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "email and password are required", "code": "BAD_REQUEST"}), 400

    user = User.find_by_email(email)

    if user is None or not User.verify_password(user, password):
        return jsonify({"error": "Invalid email or password", "code": "UNAUTHORIZED"}), 401

    token = generate_token(user_id=user["_id"], household_id=user.get("household_id"))

    return jsonify({
        "token": token,
        "user": {
            "id": user["_id"],
            "email": user["email"],
            "household_id": user.get("household_id"),
        }
    }), 200


@api_bp.route("/auth/me", methods=["GET"])
@require_auth
def me():
    """
    Return the authenticated user's profile.
    Requires: Authorization: Bearer <token>
    Returns 200 with user data. Returns 401 if token missing/invalid (handled by @require_auth).
    """
    user = g.current_user
    return jsonify({
        "id": user["_id"],
        "email": user["email"],
        "household_id": user.get("household_id"),
        "family_size": user.get("family_size", 1),
        "preferred_chain": user.get("preferred_chain"),
    }), 200


@api_bp.route("/auth/join", methods=["POST"])
@require_auth
def join_household():
    """
    Join an existing household using its invite code.
    Requires: Authorization: Bearer <token>
    Request JSON: household_code (str, required)
    Returns 200 on success. Returns 400 if code missing. Returns 404 if no household found.
    """
    user = g.current_user
    data = request.get_json(silent=True) or {}
    household_code = data.get("household_code", "").strip()

    if not household_code:
        return jsonify({"error": "household_code is required", "code": "BAD_REQUEST"}), 400

    household = Household.find_by_code(household_code)
    if household is None:
        return jsonify({"error": "Household not found", "code": "NOT_FOUND"}), 404

    Household.add_member(household["_id"], user["_id"])
    User.set_household(user["_id"], household["_id"])

    return jsonify({
        "message": "Joined household successfully",
        "household_id": household["_id"],
        "household_code": household["household_code"],
    }), 200
