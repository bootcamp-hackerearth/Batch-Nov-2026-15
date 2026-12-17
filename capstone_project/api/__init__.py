import os

from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from api import models
    from api.routes.lots import lots_bp
    from api.routes.production import production_bp
    from api.routes.serials import serials_bp
    from api.routes.shipments import shipments_bp
    from api.routes.trace import trace_bp
    from api.routes.recall import recall_bp

    app.register_blueprint(lots_bp)
    app.register_blueprint(production_bp)
    app.register_blueprint(serials_bp)
    app.register_blueprint(shipments_bp)
    app.register_blueprint(trace_bp)
    app.register_blueprint(recall_bp)

    return app
