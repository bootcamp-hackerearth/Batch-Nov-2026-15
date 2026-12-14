
from flask import Blueprint, jsonify, request

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)

students = [
    {"id": 1, "name": "Arun", "age": 21},
    {"id": 2, "name": "Rahul", "age": 22}
]


@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify(students), 200


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return jsonify(student), 200

    return jsonify({"error": "Student not found"}), 404


@students_bp.route("/", methods=["POST"])
def add_student():
    data = request.get_json()

    if not data or "name" not in data or "age" not in data:
        return jsonify({"error": "Name and age are required"}), 400

    new_student = {
        "id": max((s["id"] for s in students), default=0) + 1,
        "name": data["name"],
        "age": data["age"]
    }

    students.append(new_student)

    return jsonify(new_student), 201
