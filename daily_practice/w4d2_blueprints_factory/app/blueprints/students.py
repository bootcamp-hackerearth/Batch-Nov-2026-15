from flask import Blueprint, jsonify, request

students_bp = Blueprint("students", __name__, url_prefix="/api/students")

students = [
    {"id": 1, "name": "Rajnish Kumar", "pod": "Pod 15"},
    {"id": 2, "name": "Vethavarshini", "pod": "Pod 15"},
]


@students_bp.get("")
def list_students():
    return jsonify({"count": len(students), "students": students}), 200


@students_bp.get("/<int:student_id>")
def get_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return jsonify(student), 200
    return jsonify({"error": f"Student {student_id} not found"}), 404


@students_bp.post("")
def add_student():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Valid JSON body is required"}), 400

    name = str(data.get("name", "")).strip()
    pod = str(data.get("pod", "")).strip()

    if not name or not pod:
        return jsonify({"error": "Both 'name' and 'pod' are required"}), 400

    new_student = {
        "id": max((s["id"] for s in students), default=0) + 1,
        "name": name,
        "pod": pod,
    }
    students.append(new_student)
    return jsonify(new_student), 201
