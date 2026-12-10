
import os
from flask import Flask

from app.config import (
    DevelopmentConfig,
    ProductionConfig,
    TestingConfig
)

from app.blueprints.students import students_bp


def create_app():
    app = Flask(__name__)

    environment = os.getenv("APP_ENV", "development")

    config_map = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig
    }

    app.config.from_object(
        config_map.get(environment, DevelopmentConfig)
    )

    app.register_blueprint(students_bp)

    return app
