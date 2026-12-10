
from flask import Flask, jsonify


class DefaultConfig:
    TESTING = False
    APP_NAME = "Production Traceability API"


def create_app(config_object=None) -> Flask:

    app = Flask(__name__)

    # Load configuration
    if config_object is None:
        app.config.from_object(DefaultConfig)
    elif isinstance(config_object, dict):
        app.config.from_mapping(config_object)
    else:
        app.config.from_object(config_object)

    # GET route
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Application Factory is working!",
            "app_name": app.config["APP_NAME"]
        })

    return app
