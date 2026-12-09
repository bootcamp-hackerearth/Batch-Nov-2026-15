import os
from flask import Flask, jsonify
from app.config import CONFIG_MAP, DevelopmentConfig
from app.blueprints.students import students_bp


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)

    selected_env = (config_name or os.getenv("FLASK_ENV", "development")).lower()
    config_cls = CONFIG_MAP.get(selected_env, DevelopmentConfig)
    app.config.from_object(config_cls)

    app.register_blueprint(students_bp)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "healthy",
            "app_name": app.config["APP_NAME"],
            "environment": app.config["ENV_NAME"],
        }), 200

    return app
