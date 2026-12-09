from flask import Flask
from config import DevelopmentConfig


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Register blueprints inside the factory to avoid circular imports
    from app.routes.health import health_bp
    from app.routes.items import items_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(items_bp)

    return app