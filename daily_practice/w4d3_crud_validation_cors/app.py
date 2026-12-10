from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

# Allow requests from the frontend client origin http://localhost:5001
CORS(app, resources={r"/api/*": {"origins": "http://localhost:5001"}})

students = [
    {"id": 1, "name": "Rajnish Kumar", "email": "rajnish@ust.com", "pod": "Pod 15"},
    {"id": 2, "name": "Vethavarshini", "email": "vetha@ust.com", "pod": "Pod 15"},
]


def validate_student_payload(data: dict, partial: bool = False) -> tuple[bool, str]:
    if not partial or "name" in data:
        name = str(data.get("name", "")).strip()
        if not name:
            return False, "Field 'name' is required and cannot be empty"

    if not partial or "email" in data:
        email = str(data.get("email", "")).strip()
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            return False, "Field 'email' must be a valid email address"

    if not partial or "pod" in data:
        pod = str(data.get("pod", "")).strip()
        if not pod:
            return False, "Field 'pod' is required and cannot be empty"

    return True, ""


# Custom JSON Error Handlers
@app.errorhandler(400)
def handle_bad_request(err):
    return jsonify({"error": "Bad Request", "message": str(err)}), 400


@app.errorhandler(404)
def handle_not_found(err):
    return jsonify({"error": "Not Found", "message": "Requested resource does not exist"}), 404


@app.errorhandler(405)
def handle_method_not_allowed(err):
    return jsonify({"error": "Method Not Allowed", "message": "HTTP method not supported on this URL"}), 405


@app.errorhandler(Exception)
def handle_unexpected_error(err):
    if isinstance(err, HTTPException):
        return jsonify({"error": err.name, "message": err.description}), err.code
    return jsonify({"error": "Internal Server Error", "message": str(err)}), 500


# CRUD Endpoints
@app.get("/api/students")
def get_students():
    return jsonify({"count": len(students), "students": students}), 200


@app.get("/api/students/<int:student_id>")
def get_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({"error": "Not Found", "message": f"Student {student_id} not found"}), 404
    return jsonify(student), 200


@app.post("/api/students")
def create_student():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    is_valid, error_msg = validate_student_payload(data, partial=False)
    if not is_valid:
        return jsonify({"error": "Validation Error", "message": error_msg}), 400

    new_student = {
        "id": max((s["id"] for s in students), default=0) + 1,
        "name": str(data["name"]).strip(),
        "email": str(data["email"]).strip().lower(),
        "pod": str(data["pod"]).strip(),
    }
    students.append(new_student)
    return jsonify(new_student), 201


@app.put("/api/students/<int:student_id>")
def update_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({"error": "Not Found", "message": f"Student {student_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Bad Request", "message": "Non-empty JSON body is required"}), 400

    is_valid, error_msg = validate_student_payload(data, partial=True)
    if not is_valid:
        return jsonify({"error": "Validation Error", "message": error_msg}), 400

    if "name" in data:
        student["name"] = str(data["name"]).strip()
    if "email" in data:
        student["email"] = str(data["email"]).strip().lower()
    if "pod" in data:
        student["pod"] = str(data["pod"]).strip()

    return jsonify(student), 200


@app.delete("/api/students/<int:student_id>")
def delete_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({"error": "Not Found", "message": f"Student {student_id} not found"}), 404

    students.remove(student)
    return jsonify({"message": f"Student {student_id} deleted", "deleted": student}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
