
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary storage for tasks
tasks = [
    {"id": 1, "title": "Learn Flask"},
    {"id": 2, "title": "Practice REST API"}
]


# Hello route
@app.route("/")
def home():
    return "Hello Flask"


# GET endpoint - retrieve all tasks
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify({
        "status": "success",
        "tasks": tasks
    }), 200


# POST endpoint - create a new task
@app.route("/api/tasks", methods=["POST"])
def create_task():

    # Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "error": "Request must contain JSON data"
        }), 415

    data = request.get_json()

    # Validate input
    if not data or "title" not in data:
        return jsonify({
            "error": "Title is required"
        }), 400

    title = data["title"]

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "Title must be a non-empty string"
        }), 400

    # Generate new task
    new_task = {
        "id": max([task["id"] for task in tasks], default=0) + 1,
        "title": title.strip()
    }

    tasks.append(new_task)

    return jsonify({
        "message": "Task created successfully",
        "task": new_task
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
