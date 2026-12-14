from flask import Flask
from dotenv import load_dotenv

from api.routes.trainees import trainees_bp
from api.routes.batches import batches_bp

load_dotenv()


def create_app(config_object='config.DevelopmentConfig') -> Flask:
    app = Flask(__name__)

    app.config.from_object(config_object)

    app.register_blueprint(
        trainees_bp,
        url_prefix='/api/v1/trainees'
    )

    app.register_blueprint(
        batches_bp,
        url_prefix='/api/v1/batches'
    )

    return app