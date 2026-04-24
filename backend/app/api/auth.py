from flask import request, jsonify
from . import api_bp
from ..models.user import User
from ..models.household import Household
from ..auth.tokens import generate_token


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
