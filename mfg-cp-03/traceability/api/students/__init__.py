
from flask import Blueprint, jsonify

from .data import students

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)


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

    data = request.get_json()

    new_student = {
        "id": max(student["id"] for student in students) + 1,
        "name": data["name"],
        "email": data["email"],
        "age": data["age"]
    }

    students.append(new_student)

    return jsonify(new_student), 201


# Update an existing student
@students_bp.route("/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    data = request.get_json()

    for student in students:
        if student["id"] == student_id:

            student["name"] = data["name"]
            student["email"] = data["email"]
            student["age"] = data["age"]

            return jsonify({
                "message": "Student updated successfully",
                "student": student
            }), 200

    return jsonify({
        "error": "Student not found"
    }), 404
