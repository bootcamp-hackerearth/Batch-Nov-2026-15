
from flask import Blueprint, request, jsonify
from typing import Optional, Dict
from dataclasses import dataclass, field
from datetime import datetime


trainees_bp = Blueprint("trainees", __name__)


# =====================================
# Task 1: Response Envelope Helpers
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
# Task 2: Trainee Dataclass
# =====================================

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


# In-memory trainee storage
trainees = []


# =====================================
# Payload Validation
# =====================================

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


# =====================================
# POST /trainees
# =====================================

@trainees_bp.route("/trainees", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    # Validate request payload
    error = validate_trainee_payload(data)

    if error:
        return failure(error, 400)

    # Create Trainee object
    trainee = Trainee(
        id=len(trainees) + 1,
        name=data["name"].strip(),
        score=data["score"]
    )

    # Store trainee in memory
    trainees.append(trainee)

    # Always serialize using to_dict()
    return success(
        data=trainee.to_dict(),
        message="Trainee created successfully",
        code=201
    )


# =====================================
# GET /trainees
# =====================================

@trainees_bp.route("/trainees", methods=["GET"])
def get_trainees():

    trainee_list = [trainee.to_dict() for trainee in trainees]

    return success(
        data=trainee_list,
        message="Trainees retrieved successfully"
    )
