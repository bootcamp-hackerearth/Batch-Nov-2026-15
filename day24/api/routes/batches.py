from flask import Blueprint
from api.extensions import db
from api.models import Batch
from api.routes.trainees import success
from api.exceptions import TraineeNotFoundError

batches_bp = Blueprint("batches", __name__)

@batches_bp.route("", methods=["GET"])
def list_batches():
    batches = Batch.query.order_by(Batch.id).all()
    return success([batch.to_dict() for batch in batches])

@batches_bp.route("/<int:batch_id>", methods=["GET"])
def get_batch(batch_id):
    batch = db.session.get(Batch, batch_id)
    if batch is None:
        raise TraineeNotFoundError("batch not found")
    return success(batch.to_dict())

@batches_bp.route("/<int:batch_id>/trainees", methods=["GET"])
def get_batch_trainees(batch_id):
    batch = db.session.get(Batch, batch_id)
    if batch is None:
        raise TraineeNotFoundError("batch not found")
    return success([trainee.to_dict() for trainee in batch.trainees])
