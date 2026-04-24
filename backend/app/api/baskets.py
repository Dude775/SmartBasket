from flask import request, jsonify, g
from . import api_bp
from ..models.basket import Basket
from ..auth.decorators import require_auth
from ..data.templates_seed import BASKET_TEMPLATES


@api_bp.route("/baskets", methods=["POST"])
@require_auth
def create_basket():
    data = request.get_json(silent=True) or {}
    items = data.get("items")

    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "items must be a non-empty list", "code": "BAD_REQUEST"}), 400

    for item in items:
        pid = item.get("product_id") if isinstance(item, dict) else None
        qty = item.get("quantity") if isinstance(item, dict) else None
        if not isinstance(pid, str) or not pid:
            return jsonify({"error": "Each item requires product_id (str) and quantity (int >= 1)", "code": "BAD_REQUEST"}), 400
        if not isinstance(qty, int) or qty < 1:
            return jsonify({"error": "Each item requires product_id (str) and quantity (int >= 1)", "code": "BAD_REQUEST"}), 400

    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    save = bool(data.get("save", True))

    try:
        basket = Basket.create(household_id, items, save=save)
    except ValueError as e:
        return jsonify({"error": str(e), "code": "BAD_REQUEST"}), 400

    return jsonify(basket), 201


@api_bp.route("/baskets", methods=["GET"])
@require_auth
def list_baskets():
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    try:
        limit = int(request.args.get("limit", 50))
    except (ValueError, TypeError):
        limit = 50
    limit = min(max(limit, 1), 100)

    try:
        skip = int(request.args.get("skip", 0))
    except (ValueError, TypeError):
        skip = 0
    skip = max(skip, 0)

    baskets = Basket.find_by_household(household_id, limit, skip)
    total = Basket.count_by_household(household_id)

    return jsonify({"baskets": baskets, "total": total, "limit": limit, "skip": skip}), 200


@api_bp.route("/baskets/templates", methods=["GET"])
def get_basket_templates():
    """
    Return the 3 pre-defined template baskets.
    No auth required — templates are static catalog data.
    Returns 200 {"templates": [...]}
    Each template: {id, name, description, items: [{product_name, quantity}]}
    """
    return jsonify({"templates": BASKET_TEMPLATES}), 200


@api_bp.route("/baskets/<basket_id>", methods=["GET"])
@require_auth
def get_basket(basket_id):
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    basket = Basket.find_by_id(basket_id)
    if basket is None:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    if basket["household_id"] != household_id:
        return jsonify({"error": "Access denied", "code": "FORBIDDEN"}), 403

    return jsonify(basket), 200


@api_bp.route("/baskets/<basket_id>", methods=["DELETE"])
@require_auth
def delete_basket(basket_id):
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    deleted = Basket.delete(basket_id, household_id)
    if not deleted:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    return jsonify({"message": "Basket deleted"}), 200


@api_bp.route("/baskets/<basket_id>/items", methods=["PATCH"])
@require_auth
def update_basket_item(basket_id):
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity")

    if product_id is None or quantity is None:
        return jsonify({"error": "product_id and quantity are required", "code": "BAD_REQUEST"}), 400

    try:
        basket = Basket.update_item(basket_id, household_id, product_id, quantity)
    except ValueError as e:
        msg = str(e)
        if "Cannot edit a saved basket" in msg:
            return jsonify({"error": msg, "code": "CONFLICT"}), 409
        return jsonify({"error": msg, "code": "BAD_REQUEST"}), 400

    if basket is None:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    return jsonify(basket), 200


@api_bp.route("/baskets/<basket_id>/items/<product_id>", methods=["DELETE"])
@require_auth
def remove_basket_item(basket_id, product_id):
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    try:
        basket = Basket.remove_item(basket_id, household_id, product_id)
    except ValueError as e:
        msg = str(e)
        if "Cannot edit a saved basket" in msg:
            return jsonify({"error": msg, "code": "CONFLICT"}), 409
        return jsonify({"error": msg, "code": "BAD_REQUEST"}), 400

    if basket is None:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    return jsonify(basket), 200


@api_bp.route("/baskets/<basket_id>/save", methods=["POST"])
@require_auth
def save_basket(basket_id):
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    try:
        basket = Basket.save_draft(basket_id, household_id)
    except ValueError as e:
        msg = str(e)
        if "already saved" in msg:
            return jsonify({"error": msg, "code": "CONFLICT"}), 409
        return jsonify({"error": msg, "code": "BAD_REQUEST"}), 400

    if basket is None:
        return jsonify({"error": "Basket not found", "code": "NOT_FOUND"}), 404

    return jsonify(basket), 200
