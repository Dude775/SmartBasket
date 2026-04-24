from __future__ import annotations

from flask import jsonify, g
from . import api_bp
from ..models.prediction import Prediction
from ..models.product import Product
from ..extensions import mongo
from ..auth.decorators import require_auth


@api_bp.route("/predictions/next", methods=["GET"])
@require_auth
def get_predictions_next():
    """
    Return predicted next basket items for the authenticated household.

    Returns 200 with status='insufficient_history' when household has fewer
    than 3 saved baskets (not enough data for prediction).
    Returns 200 with status='ok' and predicted items when 3+ saved baskets exist.

    Each predicted item includes: product_id, confidence, reason.
    """
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    saved_count = mongo.db["baskets"].count_documents(
        {"household_id": household_id, "status": "saved"}
    )
    if saved_count < 3:
        return jsonify(
            {
                "status": "insufficient_history",
                "message": "Save at least 3 baskets to receive predictions",
                "items": [],
                "baskets_saved": saved_count,
                "baskets_required": 3,
            }
        ), 200

    items = Prediction.predict(household_id)
    return jsonify({"status": "ok", "items": items}), 200


@api_bp.route("/predictions/insights", methods=["GET"])
@require_auth
def get_predictions_insights():
    """
    Return per-product purchase frequency insights for the authenticated household.

    Each insight includes a human-readable 'text' field like:
      "you buy milk every 7 days"
      "you bought coffee once"
    """
    household_id = g.current_user.get("household_id")
    if not household_id:
        return jsonify({"error": "User has no household", "code": "FORBIDDEN"}), 403

    frequency_data = Prediction.analyze(household_id)

    insights = []
    for entry in frequency_data:
        product = Product.find_by_id(entry["product_id"])
        product_name = product["name"] if product else entry["product_id"]

        if entry["avg_interval_days"] is not None:
            days = int(round(entry["avg_interval_days"]))
            text = "you buy {} every {} days".format(product_name, days)
        else:
            text = "you bought {} once".format(product_name)

        last_purchased = entry["last_purchased"]
        last_purchased_str = (
            last_purchased.isoformat()
            if hasattr(last_purchased, "isoformat")
            else str(last_purchased)
        )

        insights.append(
            {
                "product_id": entry["product_id"],
                "product_name": product_name,
                "text": text,
                "avg_interval_days": entry["avg_interval_days"],
                "appearance_count": entry["appearance_count"],
                "last_purchased": last_purchased_str,
            }
        )

    return jsonify({"insights": insights, "total": len(insights)}), 200
