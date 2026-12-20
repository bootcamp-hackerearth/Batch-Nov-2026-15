
class TraineeError(Exception):
    pass


class TraineeValidationError(TraineeError):
    pass


class TraineeNotFoundError(TraineeError):
    pass


class ScoreRangeError(TraineeValidationError):
    pass
