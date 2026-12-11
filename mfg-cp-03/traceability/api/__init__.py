from flask import Flask

from .config import DevelopmentConfig
from .students import students_bp


def create_app(config_class=DevelopmentConfig):
    """Create and configure the Flask application."""

    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config_class)

    # Register Blueprints
    app.register_blueprint(students_bp)

    return app