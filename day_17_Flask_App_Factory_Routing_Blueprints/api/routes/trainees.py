
from flask import Blueprint, request, jsonify

trainees_bp = Blueprint("trainees", __name__)


# Runs only before trainee routes
@trainees_bp.before_request
def log_trainee_request():
    print("Trainee Blueprint request received")


# 1. List trainees
@trainees_bp.route("/", methods=["GET"])
def list_trainees():
    status = request.args.get("status")

    return jsonify({
        "message": "List trainees",
        "status": status
    }), 200


# 2. Get one trainee
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id):
    return jsonify({
        "message": "Get trainee",
        "trainee_id": trainee_id
    }), 200


# 3. Create trainee
@trainees_bp.route("/", methods=["POST"])
def create_trainee():
    return jsonify({
        "message": "Create trainee"
    }), 201


# 4. Replace trainee
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id):
    return jsonify({
        "message": "Replace trainee",
        "trainee_id": trainee_id
    }), 200


# 5. Delete trainee
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id):
    return "", 204
