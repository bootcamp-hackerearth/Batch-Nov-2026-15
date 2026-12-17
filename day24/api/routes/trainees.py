from flask import Blueprint, request, jsonify
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from api.extensions import db
from api.models import Trainee
from api.exceptions import BadRequestError, TraineeNotFoundError, ScoreRangeError

trainees_bp = Blueprint("trainees", __name__)

def success(data=None, message="success", code=200):
    return jsonify({"status": "success", "data": data, "message": message}), code

def validate_payload(data, partial=False):
    if not isinstance(data, dict):
        raise BadRequestError("JSON object required")
    required = ["name", "email", "score", "batch_id"]
    if not partial:
        missing = [field for field in required if field not in data]
        if missing:
            raise BadRequestError("missing fields: " + ", ".join(missing))
    if "score" in data:
        if not isinstance(data["score"], int) or not 0 <= data["score"] <= 100:
            raise ScoreRangeError("score must be between 0 and 100")
    for field in ("name", "email"):
        if field in data and (not isinstance(data[field], str) or not data[field].strip()):
            raise BadRequestError(field + " must be a non-empty string")

@trainees_bp.route("", methods=["GET"])
def list_trainees():
    stmt = select(Trainee)
    if request.args.get("status") == "passing":
        stmt = stmt.where(Trainee.score >= 60)
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)
    if page < 1 or per_page < 1 or per_page > 100:
        raise BadRequestError("page must be positive and per_page must be 1 to 100")
    stmt = stmt.limit(per_page).offset((page - 1) * per_page)
    trainees = db.session.execute(stmt).scalars().all()
    return jsonify({
        "status": "success",
        "data": [item.to_dict() for item in trainees],
        "page": page,
        "per_page": per_page
    }), 200

@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError("trainee not found")
    return success(trainee.to_dict())

@trainees_bp.route("", methods=["POST"])
def create_trainee():
    data = request.get_json(silent=True)
    validate_payload(data)
    trainee = Trainee(
        name=data["name"].strip(),
        email=data["email"].strip().lower(),
        score=data["score"],
        batch_id=data["batch_id"]
    )
    db.session.add(trainee)
    db.session.commit()
    return success(trainee.to_dict(), "created", 201)

@trainees_bp.route("/<int:trainee_id>", methods=["PUT", "PATCH"])
def update_trainee(trainee_id):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError("trainee not found")
    data = request.get_json(silent=True)
    partial = request.method == "PATCH"
    validate_payload(data, partial=partial)
    for field in ("name", "email", "score", "batch_id"):
        if field in data:
            value = data[field]
            setattr(trainee, field, value.strip().lower() if field == "email" else value.strip() if field == "name" else value)
    db.session.commit()
    return success(trainee.to_dict(), "updated")

@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError("trainee not found")
    db.session.delete(trainee)
    db.session.commit()
    return "", 204
