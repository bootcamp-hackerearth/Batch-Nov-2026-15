
from flask import Blueprint, request, jsonify
from typing import Optional, Dict

trainees_bp = Blueprint("trainees", __name__)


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


@trainees_bp.route("/trainees", methods=["POST"])
def create_trainee():

    data = request.get_json(silent=True)

    print(data)

  
    error = validate_trainee_payload(data)

    if error:
        return jsonify({"error": error}), 400

    return jsonify(data), 200
