class TraineeError(Exception):
    status_code = 400

class BadRequestError(TraineeError):
    status_code = 400

class TraineeNotFoundError(TraineeError):
    status_code = 404

class DuplicateEmailError(TraineeError):
    status_code = 409

class ScoreRangeError(TraineeError):
    status_code = 422
