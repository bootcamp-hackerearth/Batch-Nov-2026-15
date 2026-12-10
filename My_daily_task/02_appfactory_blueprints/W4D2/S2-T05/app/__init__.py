import os

from flask import Flask, jsonify
from dotenv import load_dotenv
from api.routes.trainees import register_trainee_routes

from app.config import (
    DevelopmentConfig,
    TestConfig,
    ProductionConfig
)


def create_app(config_object="development"):

    load_dotenv()

    app = Flask(__name__)

    config_mapping = {
        "development": DevelopmentConfig,
        "testing": TestConfig,
        "production": ProductionConfig
    }

    if config_object not in config_mapping:
        raise ValueError("Invalid configuration")

    if config_object == "production":
        os.environ["DATABASE_URL"]

    app.config.from_object(config_mapping[config_object])

    # Default home route
    @app.route("/")
    def home():
        return jsonify({
            "message": "Flask application is running!"
        })

    # Register Students Blueprint
    from app.Students.routes import students
    app.register_blueprint(students, url_prefix="/students")
    
    register_trainee_routes(app)
    return app