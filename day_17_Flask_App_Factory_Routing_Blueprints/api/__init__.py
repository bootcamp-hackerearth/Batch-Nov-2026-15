
from flask import Flask
from config import DevelopmentConfig, TestConfig, ProductionConfig

from api.routes.trainees import trainees_bp
from api.routes.batches import batches_bp


def create_app(config_object="development"):
    app = Flask(__name__)

    configs = {
        "development": DevelopmentConfig,
        "testing": TestConfig,
        "production": ProductionConfig
    }

    app.config.from_object(configs[config_object])

    # Register both Blueprints
    app.register_blueprint(
        trainees_bp,
        url_prefix="/api/v2/trainees"
    )

    app.register_blueprint(
        batches_bp,
        url_prefix="/api/v1/batches"
    )

    return app
