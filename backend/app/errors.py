import os
from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):
    """Register unified JSON error handlers for all error types."""

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": str(e.description), "code": "BAD_REQUEST"}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": "Authentication required", "code": "UNAUTHORIZED"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": "Permission denied", "code": "FORBIDDEN"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found", "code": "NOT_FOUND"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed", "code": "METHOD_NOT_ALLOWED"}), 405

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"error": str(e.description), "code": "UNPROCESSABLE"}), 422

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error", "code": "INTERNAL_ERROR"}), 500

    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        """Catch-all for any other HTTP exceptions not listed above."""
        return jsonify({"error": e.description, "code": e.name.upper().replace(" ", "_")}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        """Catch unhandled Python exceptions — never expose stack trace to client."""
        app.logger.exception(f"Unhandled exception: {e}")
        if os.environ.get("FLASK_DEBUG") == "1":
            return jsonify({"error": f"{type(e).__name__}: {str(e)}", "code": "INTERNAL_ERROR"}), 500
        return jsonify({"error": "Internal server error", "code": "INTERNAL_ERROR"}), 500
