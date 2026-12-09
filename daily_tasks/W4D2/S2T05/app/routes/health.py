from flask import Blueprint, current_app, jsonify

health_bp = Blueprint("health", __name__, url_prefix="/api/health")


@health_bp.route("", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "app_name": current_app.config["APP_NAME"],
        "environment": current_app.config["APP_ENV"],
    }), 200