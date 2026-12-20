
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


def create_app():

    app = Flask(__name__)

    # Load configuration
    app.config.from_object(Config)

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

    # Specific handler: Score range error
    @app.errorhandler(ScoreRangeError)
    def handle_score_range_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 422

    # Specific handler: Validation error
    @app.errorhandler(TraineeValidationError)
    def handle_validation_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    # Specific handler: Trainee not found
    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 404

    # Base handler: Other trainee errors
    @app.errorhandler(TraineeError)
    def handle_trainee_error(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    # Temporary route to test 500 error
    @app.route("/debug/broken")
    def broken_route():
        raise RuntimeError("Deliberate test error")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
