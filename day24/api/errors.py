import logging
from flask import jsonify
from sqlalchemy.exc import IntegrityError
from api.exceptions import (
    TraineeError, BadRequestError, TraineeNotFoundError,
    DuplicateEmailError, ScoreRangeError
)

log = logging.getLogger(__name__)

def error_response(message, code):
    return jsonify({"status": "error", "data": None, "message": message}), code

def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return error_response("not found", 404)

    @app.errorhandler(500)
    def server_error(error):
        log.exception("Unhandled server error")
        return error_response("internal server error", 500)

    @app.errorhandler(IntegrityError)
    def integrity_error(error):
        from api.extensions import db
        db.session.rollback()
        return error_response("conflict: record already exists or is referenced", 409)

    @app.errorhandler(TraineeError)
    def trainee_error(error):
        return error_response(str(error), error.status_code)

    @app.errorhandler(Exception)
    def unexpected_error(error):
        log.exception("Unexpected error")
        return error_response("internal server error", 500)
