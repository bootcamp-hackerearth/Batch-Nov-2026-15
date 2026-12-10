
from flask import Flask
from config import DevelopmentConfig, TestConfig, ProductionConfig


def create_app(config_object="development"):
    app = Flask(__name__)

    configs = {
        "development": DevelopmentConfig,
        "testing": TestConfig,
        "production": ProductionConfig
    }

    app.config.from_object(configs[config_object])

    # Register trainee routes
    from api.routes.trainees import register_trainee_routes
    register_trainee_routes(app)

    return app
