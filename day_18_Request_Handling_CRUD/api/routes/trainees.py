
from flask import Blueprint, request, jsonify
from typing import Optional, Dict
from dataclasses import dataclass, field
from datetime import datetime


trainees_bp = Blueprint("trainees", __name__)

# In-memory storage
trainees = []



# Response Envelope Helpers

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



# Trainee Dataclass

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


# Validation Function


def validate_trainee_payload(data: Optional[Dict]) -> Optional[str]:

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
        return "Score must be between 0 and 100"

    return None


# Find Trainee Helper


def find_trainee(trainee_id: int) -> Optional[Trainee]:

    for trainee in trainees:
        if trainee.id == trainee_id:
            return trainee

    return None


# GET: List All Trainees



# =====================================
# GET: List, Filter and Paginate Trainees
# =====================================

@trainees_bp.route("/trainees", methods=["GET"])
def get_trainees():

    # Read query parameters
    status = request.args.get("status")

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    # Validate pagination values
    if page < 1:
        return failure("Page must be at least 1", 400)

    if per_page < 1:
        return failure("Per page must be at least 1", 400)

    # Start with all trainees
    filtered_trainees = trainees.copy()

    # Apply filtering BEFORE pagination
    if status == "passing":
        filtered_trainees = [
            trainee for trainee in filtered_trainees
            if trainee.score >= 60
        ]

    elif status is not None:
        return failure("Invalid status filter", 400)

    # Total after filtering, before pagination
    total = len(filtered_trainees)

    # Calculate pagination indexes
    start = (page - 1) * per_page
    end = start + per_page

    # Apply pagination
    paginated_trainees = filtered_trainees[start:end]

    # Convert dataclass objects to dictionaries
    trainee_list = [
        trainee.to_dict()
        for trainee in paginated_trainees
    ]

    # Return response envelope with pagination metadata
    response, code = success(
        data=trainee_list,
        message="Trainees retrieved successfully"
    )

    response_data = response.get_json()

    response_data["page"] = page
    response_data["per_page"] = per_page
    response_data["total"] = total

    return jsonify(response_data), code




# GET: Get One Trainee


@trainees_bp.route("/trainees/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    return success(
        data=trainee.to_dict(),
        message="Trainee retrieved successfully"
    )


# POST: Create Trainee


@trainees_bp.route("/trainees", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    new_id = max(
        [trainee.id for trainee in trainees],
        default=0
    ) + 1

    trainee = Trainee(
        id=new_id,
        name=data["name"].strip(),
        score=data["score"]
    )

    trainees.append(trainee)

    return success(
        data=trainee.to_dict(),
        message="Trainee created successfully",
        code=201
    )


# PUT: Replace Entire Trainee


@trainees_bp.route("/trainees/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    data = request.get_json(silent=True)

    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    # Replace all editable fields
    trainee.name = data["name"].strip()
    trainee.score = data["score"]

    return success(
        data=trainee.to_dict(),
        message="Trainee replaced successfully"
    )



# PATCH: Update Selected Fields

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

    # Reject unsupported fields
    allowed_fields = {"name", "score"}

    if not set(data.keys()).issubset(allowed_fields):
        return failure("Only name and score can be updated", 400)

    # Validate name only if supplied
    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return failure("Name must be a non-empty string", 400)

    # Validate score only if supplied
    if "score" in data:
        if type(data["score"]) is not int:
            return failure("Score must be an integer", 400)

        if not 0 <= data["score"] <= 100:
            return failure("Score must be between 0 and 100", 400)

    # Update only the supplied fields
    if "name" in data:
        trainee.name = data["name"].strip()

    if "score" in data:
        trainee.score = data["score"]

    return success(
        data=trainee.to_dict(),
        message="Trainee updated successfully"
    )



# DELETE: Delete Trainee


@trainees_bp.route("/trainees/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):

    trainee = find_trainee(trainee_id)

    if trainee is None:
        return failure("Trainee not found", 404)

    trainees.remove(trainee)

    # HTTP 204 must have no response body
    return "", 204
