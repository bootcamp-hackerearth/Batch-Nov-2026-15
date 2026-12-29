import os
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from traceability.api.blueprints.lots import lots_bp
from traceability.api.blueprints.production_orders import po_bp
from traceability.api.blueprints.recall import recall_bp
from traceability.api.blueprints.serials import serials_bp
from traceability.api.blueprints.shipments import shipments_bp
from traceability.api.blueprints.trace import trace_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "mfg-cp03-dev-secret")

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://localhost:5001",
                    "http://127.0.0.1:5001",
                    "http://localhost:8000",
                    "http://127.0.0.1:8000",
                    "http://localhost:5500",
                    "http://127.0.0.1:5500",
                ]
            }
        },
    )
    app.register_blueprint(lots_bp)
    app.register_blueprint(po_bp)
    app.register_blueprint(serials_bp)
    app.register_blueprint(shipments_bp)
    app.register_blueprint(trace_bp)
    app.register_blueprint(recall_bp)

    @app.get("/api/v1/health")
    def health():
        return jsonify({"status": "ok", "service": "MFG-CP-03 Traceability API"}), 200

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        return jsonify({"error": err.name, "message": err.description}), err.code

    # OPTIONAL: Delete Lot & Genealogy Branch plugin (remove dev_lot_delete.py to disable API + UI)
    try:
        from .blueprints.dev_lot_delete import dev_delete_bp
        app.register_blueprint(dev_delete_bp)
    except ImportError:
        pass

    return app
