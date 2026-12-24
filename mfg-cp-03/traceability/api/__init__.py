
from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from .config import DevelopmentConfig
from .lots import lots_bp
from .production_orders import production_orders_bp
from .shipments import shipments_bp
from .serials import serials_bp
from .trace import trace_bp
from .recall import recall_bp

from traceability.config import DATABASE_URL
from traceability.database import Base

# Reuse the existing SQLAlchemy model metadata.
db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(config_class=DevelopmentConfig):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    app.config.from_object(config_class)

    # Database configuration for Flask-Migrate.
    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    CORS(app, origins=["http://localhost:5001"])

    # Register Blueprints
    app.register_blueprint(lots_bp)
    app.register_blueprint(production_orders_bp)
    app.register_blueprint(serials_bp)
    app.register_blueprint(shipments_bp)
    app.register_blueprint(trace_bp)
    app.register_blueprint(recall_bp)

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app
