
from flask import Flask, jsonify

from config import Config
from extensions import db
from api.routes.trainees import trainees_bp
from models.trainee import Trainee

from api.errors import (
    TraineeError,
    TraineeValidationError,
    TraineeNotFoundError,
    ScoreRangeError
)


def create_app(config_object=None):

    app = Flask(__name__)

    # Load configuration
    if config_object is None:
        app.config.from_object(Config)
    else:
        app.config.from_object(config_object)

    # Initialize database
    db.init_app(app)

    # Register blueprint
    app.register_blueprint(trainees_bp)

    # Create database tables
    with app.app_context():
        db.create_all()

    # Global 404 handler
    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Resource not found"
        }), 404

    # Global 500 handler
    @app.errorhandler(500)
    def handle_500(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "Internal server error"
        }), 500

    # Score range error
    @app.errorhandler(ScoreRangeError)
    def handle_score_range_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 422

    # Validation error
    @app.errorhandler(TraineeValidationError)
    def handle_validation_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    # Trainee not found
    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 404

    # Base trainee error
    @app.errorhandler(TraineeError)
    def handle_trainee_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=False)
