from flask import Blueprint, current_app, jsonify
from sqlalchemy import text
from db.models import db

health_bp = Blueprint("health", __name__, url_prefix="/api/v1/health")


@health_bp.route("", methods=["GET"])
def health_check():
    db.session.execute(text("SELECT 1"))
    return jsonify({
        "status": "ok",
        "app_name": current_app.config["APP_NAME"],
        "environment": current_app.config["APP_ENV"],
        "database": "connected",
    }), 200