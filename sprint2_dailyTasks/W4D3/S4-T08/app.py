
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

# Enable CORS for frontend
CORS(app, origins=["http://localhost:5001"])

# In-memory student database
students = [
    {"id": 1, "name": "Arun", "age": 21, "email": "arun@gmail.com"},
    {"id": 2, "name": "Rahul", "age": 22, "email": "rahul@gmail.com"}
]


# Helper function to validate student data
def validate_student(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    required_fields = ["name", "age", "email"]

    for field in required_fields:
        if field not in data:
            return f"{field} is required"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Name must be a non-empty string"

    if not isinstance(data["age"], int) or isinstance(data["age"], bool) or data["age"] <= 0:
        return "Age must be a positive integer"

    if not isinstance(data["email"], str) or "@" not in data["email"]:
        return "Enter a valid email"

    return None


# GET - Retrieve all students
@app.route('/students', methods=['GET'])
def get_students():
    return jsonify(students), 200


# GET - Retrieve student by ID
@app.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student), 200


# POST - Create student
@app.route('/students', methods=['POST'])
def create_student():
    data = request.get_json(silent=True)

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    new_id = max((s["id"] for s in students), default=0) + 1

    new_student = {
        "id": new_id,
        "name": data["name"].strip(),
        "age": data["age"],
        "email": data["email"].strip()
    }

    students.append(new_student)

    return jsonify(new_student), 201


# PUT - Update student
@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    data = request.get_json(silent=True)

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    student["name"] = data["name"].strip()
    student["age"] = data["age"]
    student["email"] = data["email"].strip()

    return jsonify(student), 200


# DELETE - Delete student
@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    students.remove(student)

    return jsonify({"message": "Student deleted successfully"}), 200


# JSON error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request"}), 400


if __name__ == '__main__':
    app.run(debug=True)
