
from flask import Flask, request, jsonify
from flask_cors import CORS
import re

app = Flask(__name__)

CORS(app, resources={
    r"/*": {"origins": ["http://localhost:5001"]}
})

students = []
next_id = 1


def validate_student(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    name = data.get("name")
    email = data.get("email")
    age = data.get("age")

    if not isinstance(name, str) or not name.strip():
        return "Name is required and must be a non-empty string"

    if not isinstance(email, str) or not email.strip():
        return "Email is required"

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Enter a valid email address"

    if isinstance(age, bool) or not isinstance(age, int) or age <= 0:
        return "Age must be a positive integer"

    return None


@app.route("/students", methods=["POST"])
def create_student():
    global next_id

    data = request.get_json(silent=True)
    error = validate_student(data)

    if error:
        return jsonify({"error": error}), 400

    student = {
        "id": next_id,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"]
    }

    students.append(student)
    next_id += 1

    return jsonify(student), 201


@app.route("/students", methods=["GET"])
def get_students():
    return jsonify(students), 200


@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id), None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student), 200


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id), None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    data = request.get_json(silent=True)
    error = validate_student(data)

    if error:
        return jsonify({"error": error}), 400

    student["name"] = data["name"].strip()
    student["email"] = data["email"].strip()
    student["age"] = data["age"]

    return jsonify(student), 200


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id), None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    students.remove(student)

    return jsonify({"message": "Student deleted successfully"}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
