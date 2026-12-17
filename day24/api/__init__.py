import os
from flask import Flask
from flask_cors import CORS
from config import Config
from api.extensions import db, migrate
from api.errors import register_error_handlers

def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("DATABASE_URL is missing. Configure it in your .env file.")

    db.init_app(app)
    migrate.init_app(app, db)

    origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5001").split(",")
    CORS(app, resources={r"/api/*": {"origins": [x.strip() for x in origins]}})

    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp
    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")

    register_error_handlers(app)

    @app.cli.command("init-db")
    def init_db():
        from api.models import Batch, Trainee
        db.create_all()
        print("Database tables created.")

    return app
