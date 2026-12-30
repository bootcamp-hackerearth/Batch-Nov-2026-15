
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
# Locate the frontend directory at the repository root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder=str(FRONTEND_DIR / "templates"),
        static_folder=str(FRONTEND_DIR / "static"),
        static_url_path="/static",
    )

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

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

    @app.route("/")
    def dashboard():
     return render_template("dashboard.html")

    @app.route("/lots")
    def lots_page():
     return render_template("lots.html")

    @app.route("/production")
    def production_page():
     return render_template("production.html")

    @app.route("/serials")
    def serials_page():
     return render_template("serials.html")

    @app.route("/shipments")
    def shipments_page():
      return render_template("shipments.html")

    return app
