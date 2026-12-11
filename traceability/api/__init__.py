import os
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from traceability.api.blueprints.lots import lots_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "mfg-cp03-dev-secret")

    CORS(app, resources={r"/api/*": {"origins": "http://localhost:5001"}})
    app.register_blueprint(lots_bp)

    @app.get("/api/v1/health")
    def health():
        return jsonify({"status": "ok", "service": "MFG-CP-03 Traceability API"}), 200

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        return jsonify({"error": err.name, "message": err.description}), err.code

    return app
