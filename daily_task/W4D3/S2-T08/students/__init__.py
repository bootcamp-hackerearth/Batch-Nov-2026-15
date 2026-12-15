
from flask import Blueprint, jsonify
import re
from .data import students

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)

def validate_student_data(data):

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    required_fields = ["name", "email", "age"]

    for field in required_fields:
        if field not in data:
            return f"{field} is required"

    # Validate name
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must not be empty"

    # Validate email
    if not isinstance(data["email"], str):
        return "Email must be a valid email address"

    email_pattern = r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$"

    if not re.match(email_pattern, data["email"]):
        return "Email must be a valid email address"

    # Validate age
    if isinstance(data["age"], bool) or not isinstance(data["age"], int):
        return "Age must be an integer"

    if data["age"] <= 0:
        return "Age must be greater than zero"

    return None


# Get all students
@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({
        "students": students
    }), 200


# Get a student by ID
@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):

    for student in students:
        if student["id"] == student_id:
            return jsonify(student), 200

    return jsonify({
        "error": "Student not found"
    }), 404



from flask import Blueprint, jsonify, request

from .data import students

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)


@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({"students": students}), 200


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return jsonify(student), 200

    return jsonify({"error": "Student not found"}), 404


# Create a new student
@students_bp.route("/", methods=["POST"])
def create_student():

    data = re
    data = request.get_json(silent=True)

    error = validate_student_data(data)

    if error:
        return jsonify({"error": error}), 400

    new_student = {
        "id": max(
            (student["id"] for student in students),
            default=0
        ) + 1,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"]
    }

    students.append(new_student)

    return jsonify(new_student), 201


# Update an existing student
@students_bp.route("/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    data = request.get_json(silent=True)

    error = validate_student_data(data)

    if error:
        return jsonify({"error": error}), 400

    for student in students:
        if student["id"] == student_id:

            student["name"] = data["name"].strip()
            student["email"] = data["email"].strip()
            student["age"] = data["age"]

            return jsonify({
                "message": "Student updated successfully",
                "student": student
            }), 200

    return jsonify({"error": "Student not found"}), 404


# Delete a student
@students_bp.route("/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):

    for student in students:
        if student["id"] == student_id:

            students.remove(student)

            return jsonify({
                "message": "Student deleted successfully"
            }), 200

    return jsonify({
        "error": "Student not found"
    }), 404
