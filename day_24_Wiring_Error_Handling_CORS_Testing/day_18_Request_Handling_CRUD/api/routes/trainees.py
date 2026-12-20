
from flask import Blueprint, request, jsonify
from sqlalchemy import select, func

from extensions import db
from models.trainee import Trainee


trainees_bp = Blueprint("trainees", __name__)
from api.errors import (
    TraineeValidationError,
    TraineeNotFoundError,
    ScoreRangeError
)

# =====================================
# RESPONSE ENVELOPE HELPERS
# =====================================

def success(data=None, message=None, code=200):

    return jsonify({
        "status": "success",
        "data": data,
        "message": message
    }), code


def failure(message, code=400):

    return jsonify({
        "status": "error",
        "data": None,
        "message": message
    }), code


# =====================================
# VALIDATION
# =====================================

def validate_trainee_payload(data):

    if data is None:
        return "Request body is required"

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if "name" not in data or "score" not in data:
        return "Name and score are required"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must be a non-empty string"

    if type(data["score"]) is not int:
        return "Score must be an integer"

    if not 0 <= data["score"] <= 100:
        raise ScoreRangeError("Score must be between 0 and 100")

    return None


# =====================================
# FIND TRAINEE
# =====================================

def find_trainee(trainee_id):

    return db.session.get(Trainee, trainee_id)


# =====================================
# GET: LIST TRAINEES
# FILTERING + PAGINATION
# =====================================

@trainees_bp.route("/trainees", methods=["GET"])
def get_trainees():

    status = request.args.get("status")

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    if page < 1:
        return failure("Page must be at least 1", 400)

    if per_page < 1:
        return failure("Per page must be at least 1", 400)

    # Build SQL conditions
    conditions = []

    if status == "passing":
        conditions.append(Trainee.score >= 60)

    elif status is not None:
        return failure("Invalid status filter", 400)

    # Count matching records BEFORE pagination
    total_query = select(func.count()).select_from(Trainee).where(
        *conditions
    )

    total = db.session.scalar(total_query)

    # Apply filtering, ordering and pagination in SQL
    query = (
        select(Trainee)
        .where(*conditions)
        .order_by(Trainee.id)
        .limit(per_page)
        .offset((page - 1) * per_page)
    )

    result = db.session.execute(query)

    trainee_list = [
        trainee.to_dict()
        for trainee in result.scalars().all()
    ]

    response = {
        "status": "success",
        "data": trainee_list,
        "message": "Trainees retrieved successfully",
        "page": page,
        "per_page": per_page,
        "total": total
    }

    return jsonify(response), 200


# =====================================
# GET: SINGLE TRAINEE
# =====================================

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    return success(
        data=trainee.to_dict(),
        message="Trainee retrieved successfully"
    )


# =====================================
# POST: CREATE TRAINEE
# =====================================

@trainees_bp.route("/trainees", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    trainee = Trainee(
        name=data["name"].strip(),
        score=data["score"]
    )

    db.session.add(trainee)
    db.session.commit()

    return success(
        data=trainee.to_dict(),
        message="Trainee created successfully",
        code=201
    )


# =====================================
# PUT: REPLACE TRAINEE
# =====================================

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    trainee.name = data["name"].strip()
    trainee.score = data["score"]

    db.session.commit()

    return success(
        data=trainee.to_dict(),
        message="Trainee replaced successfully"
    )


# =====================================
# PATCH: PARTIAL UPDATE
# =====================================

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    data = request.get_json(silent=True)

    if data is None:
        return failure("Request body is required", 400)

    if not isinstance(data, dict):
        return failure("Request body must be a JSON object", 400)

    if not data:
        return failure("At least one field is required", 400)

    allowed_fields = {"name", "score"}

    if not set(data).issubset(allowed_fields):
        return failure("Only name and score can be updated", 400)

    # Validate supplied name
    if "name" in data:

        if not isinstance(data["name"], str) or not data["name"].strip():
            return failure("Name must be a non-empty string", 400)

    # Validate supplied score
    if "score" in data:

        if type(data["score"]) is not int:
            return failure("Score must be an integer", 400)

        if not 0 <= data["score"] <= 100:
         raise ScoreRangeError("Score must be between 0 and 100")

    # Update only supplied fields
    if "name" in data:
        trainee.name = data["name"].strip()

    if "score" in data:
        trainee.score = data["score"]

    db.session.commit()

    return success(
        data=trainee.to_dict(),
        message="Trainee updated successfully"
    )


# =====================================
# DELETE: REMOVE TRAINEE
# =====================================

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    db.session.delete(trainee)
    db.session.commit()

    return "", 204
