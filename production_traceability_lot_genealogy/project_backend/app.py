from flask import Flask, jsonify
from flask_cors import CORS
from extensions import db, migrate

# Import models so Flask-Migrate can detect all tables
from models import (
    Lot,
    LotHold,
    ProductionOrder,
    Serial,
    Shipment,
    ShipmentLine,
    GenealogyLink
)

# Import routes
from routes.lot_routes import lot_bp
from routes.production_routes import production_bp
from routes.serial_routes import serial_bp
from routes.shipment_routes import shipment_bp
from routes.hold_routes import hold_bp
from routes.trace_routes import trace_bp


def create_app(test_config=None):

    app = Flask(__name__)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": ["http://127.0.0.1:5500"]
            }
        },
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"]
    )
    # Load configuration from config.py and .env
    app.config.from_object("config.Config")

    # Override configuration during testing
    if test_config:
        app.config.update(test_config)

    # Initialize database
    db.init_app(app)

    # Initialize Flask-Migrate
    migrate.init_app(app, db)

    # Register API blueprints
    app.register_blueprint(lot_bp)
    app.register_blueprint(production_bp)
    app.register_blueprint(serial_bp)
    app.register_blueprint(shipment_bp)
    app.register_blueprint(hold_bp)
    app.register_blueprint(trace_bp)

    # Home endpoint
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Production Traceability & Lot Genealogy API is running"
        }), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
