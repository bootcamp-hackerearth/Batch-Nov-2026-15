
from flask import jsonify
from api.students import students_bp

students = [
    {"id": 1, "name": "Vethavarshini"},
    {"id": 2, "name": "Yogavarshini"}
]

@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify(students)

@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student)
