from flask import jsonify
from pymongo.errors import ConnectionFailure
from . import api_bp
from ..extensions import mongo


@api_bp.route("/health", methods=["GET"])
def health_check():
    """Returns service health including MongoDB connectivity."""
    try:
        # Lightweight ping — does not read/write data
        mongo.cx.admin.command("ping")
        db_status = "ok"
    except (ConnectionFailure, Exception) as e:
        db_status = f"error: {str(e)}"

    status = "ok" if db_status == "ok" else "degraded"
    http_code = 200 if status == "ok" else 503

    return jsonify({
        "status": status,
        "database": db_status,
        "service": "smartbasket-api"
    }), http_code
