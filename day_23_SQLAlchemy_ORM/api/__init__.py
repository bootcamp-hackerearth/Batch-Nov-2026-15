import os
from flask import Flask
from dotenv import load_dotenv

from api.extensions import db


def create_app():

    # Load environment variables
    load_dotenv()

    # Create Flask application
    app = Flask(__name__)

    # Configure application
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "SQLALCHEMY_DATABASE_URI"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    app.config["SQLALCHEMY_ECHO"] = (
    os.getenv("SQLALCHEMY_ECHO", "False").lower() == "true"
)
    # Initialize SQLAlchemy
    db.init_app(app)

    return app