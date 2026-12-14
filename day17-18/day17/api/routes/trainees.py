from flask import Blueprint, request, jsonify
from dataclasses import dataclass, field
from datetime import datetime


trainees_bp = Blueprint("trainees", __name__)

# In-memory storage for Day 18.
trainees = {}
next_id = 1


# --------------------------------------------------
# Assignment 2: Trainee dataclass
# --------------------------------------------------

@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            score=data["score"]
        )


# --------------------------------------------------
# Assignment 2: Standard response helpers
# --------------------------------------------------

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


# --------------------------------------------------
# Assignment 1: Input validation
# --------------------------------------------------

def validate_trainee(data):
    if not data:
        return "Request body is required"

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if "name" not in data:
        return "Name is required"

    if "score" not in data:
        return "Score is required"

    name = data["name"]
    score = data["score"]

    if not isinstance(name, str) or not name.strip():
        return "Name must be a non-empty string"

    if len(name.strip()) > 50:
        return "Name cannot exceed 50 characters"

    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(score, bool) or not isinstance(score, int):
        return "Score must be an integer"

    if score < 0 or score > 100:
        return "Score must be between 0 and 100"

    return None


# --------------------------------------------------
# Helper: Find trainee by ID
# --------------------------------------------------

def find_trainee(trainee_id) -> Trainee | None:
    return trainees.get(trainee_id)


# --------------------------------------------------
# Assignment 3: GET all trainees
# Assignment 4: Filtering and pagination
# --------------------------------------------------

@trainees_bp.route("/trainees", methods=["GET"])
def get_trainees():

    result = list(trainees.values())

    # Assignment 4: Filter passing trainees.
    status = request.args.get("status")

    if status == "passing":
        result = [
            trainee for trainee in result
            if trainee.score >= 60
        ]
    elif status is not None:
        return failure("Invalid status filter", 400)

    # Total is calculated after filtering.
    total = len(result)

    # Pagination.
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    if page < 1 or per_page < 1:
        return failure("Page and per_page must be positive integers", 400)

    start = (page - 1) * per_page
    end = start + per_page

    paginated_result = result[start:end]

    return success({
        "trainees": [
            trainee.to_dict() for trainee in paginated_result
        ],
        "page": page,
        "per_page": per_page,
        "total": total
    })


# --------------------------------------------------
# Assignment 3: GET one trainee
# --------------------------------------------------

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    return success(trainee.to_dict())


# --------------------------------------------------
# Assignment 3: POST create trainee
# --------------------------------------------------

@trainees_bp.route("/trainees", methods=["POST"])
def create_trainee():

    global next_id

    data = request.get_json(silent=True)

    error = validate_trainee(data)

    if error:
        return failure(error, 400)

    # Stretch task: prevent duplicate names.
    for trainee in trainees.values():
        if trainee.name.lower() == data["name"].strip().lower():
            return failure("Trainee name already exists", 409)

    trainee = Trainee(
        id=next_id,
        name=data["name"].strip(),
        score=data["score"]
    )

    trainees[next_id] = trainee
    next_id += 1

    return success(
        trainee.to_dict(),
        "Trainee created successfully",
        201
    )


# --------------------------------------------------
# Assignment 3: PUT replace trainee
# --------------------------------------------------

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["PUT"])
def update_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    data = request.get_json(silent=True)

    # PUT requires the complete payload.
    error = validate_trainee(data)

    if error:
        return failure(error, 400)

    for other_id, other in trainees.items():
        if (
            other_id != trainee_id
            and other.name.lower() == data["name"].strip().lower()
        ):
            return failure("Trainee name already exists", 409)

    trainee.name = data["name"].strip()
    trainee.score = data["score"]

    return success(
        trainee.to_dict(),
        "Trainee updated successfully"
    )


# --------------------------------------------------
# Assignment 3: PATCH partial update
# --------------------------------------------------

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["PATCH"])
def patch_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return failure("A non-empty JSON object is required", 400)

    allowed_fields = {"name", "score"}

    if not set(data.keys()).issubset(allowed_fields):
        return failure("Only name and score can be updated", 400)

    updated_name = data.get("name", trainee.name)
    updated_score = data.get("score", trainee.score)

    # Validate the complete updated record.
    error = validate_trainee({
        "name": updated_name,
        "score": updated_score
    })

    if error:
        return failure(error, 400)

    for other_id, other in trainees.items():
        if (
            other_id != trainee_id
            and other.name.lower() == updated_name.strip().lower()
        ):
            return failure("Trainee name already exists", 409)

    trainee.name = updated_name.strip()
    trainee.score = updated_score

    return success(
        trainee.to_dict(),
        "Trainee partially updated successfully"
    )


# --------------------------------------------------
# Assignment 3: DELETE trainee
# --------------------------------------------------

@trainees_bp.route("/trainees/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    del trainees[trainee_id]

    return "", 204