from flask import request, jsonify
from . import api_bp
from ..models.product import Product


@api_bp.route("/products", methods=["GET"])
def get_products():
    """
    Return a paginated, filterable list of products. No auth required.

    Query params:
      q        (str)  — name substring, case-insensitive Hebrew/Latin regex
      category (str)  — exact category match (e.g. "מוצרי חלב")
      limit    (int)  — results per page, default 50, max 100
      skip     (int)  — offset, default 0, min 0

    Returns 200 {"products": [...], "total": N, "limit": N, "skip": N}
    """
    q = request.args.get("q", "").strip() or None
    category = request.args.get("category", "").strip() or None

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

    products = Product.search(query=q, category=category, limit=limit, skip=skip)
    total = Product.count(query=q, category=category)

    return jsonify({
        "products": products,
        "total": total,
        "limit": limit,
        "skip": skip,
    }), 200


@api_bp.route("/products/<product_id>", methods=["GET"])
def get_product(product_id):
    """
    Return a single product by ObjectId string. No auth required.

    Returns 200 with product document on success.
    Returns 404 {"error": "Product not found", "code": "NOT_FOUND"} if not found.
    """
    product = Product.find_by_id(product_id)
    if product is None:
        return jsonify({"error": "Product not found", "code": "NOT_FOUND"}), 404

    return jsonify(product), 200
