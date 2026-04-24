import os
from flask import Flask
from .extensions import mongo
from .api import api_bp
from .errors import register_error_handlers
from .models.user import User
from .models.household import Household
from .models.product import Product
from .models.basket import Basket
from .models.prediction import Prediction
from .models.price import Price


def create_app():
    app = Flask(__name__)

    # Config from environment variables (loaded by docker-compose env_file)
    app.config["MONGO_URI"] = os.environ["MONGO_URI"]
    app.config["JWT_SECRET"] = os.environ.get("JWT_SECRET", "dev_secret_change_me")

    # Initialize extensions
    mongo.init_app(app)

    # Verify MongoDB connection on startup and create indexes
    with app.app_context():
        try:
            mongo.cx.admin.command("ping")
            app.logger.info("MongoDB connected successfully")
            # Ensure DB indexes on startup
            User.ensure_indexes()
            Household.ensure_indexes()
            Product.ensure_indexes()
            Basket.ensure_indexes()
            Prediction.ensure_indexes()
            seeded = Product.seed()
            if seeded:
                app.logger.info(f"Seeded {seeded} products into catalog")
            else:
                app.logger.info("Products already seeded, skipping")
            Price.ensure_indexes()
            seeded = Price.seed()
            if seeded:
                app.logger.info(f"Seeded {seeded} prices into prices collection")
            else:
                app.logger.info("Prices already seeded, skipping")
        except Exception as e:
            app.logger.error(f"MongoDB connection failed: {e}")
            # Do NOT raise here — let Flask start; health endpoint will reflect status

    # Register blueprints
    app.register_blueprint(api_bp)

    # Register unified JSON error handlers
    register_error_handlers(app)

    return app
