
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary storage for our items
items = []


# Home route
@app.route("/")
def home():
    return "Hello! Flask application is running."


# GET API - Retrieve all items
@app.route("/api/items", methods=["GET"])
def get_items():
    return jsonify({
        "items": items
    }), 200


# POST API - Create a new item
@app.route("/api/items", methods=["POST"])
def create_item():

    data = request.get_json(silent=True)

    # Check whether valid JSON object was received
    if not isinstance(data, dict):
        return jsonify({
            "error": "Valid JSON object is required"
        }), 400

    # Check whether name is provided
    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Item name is required"
        }), 400

    # Create and store the item
    new_item = {
        "id": len(items) + 1,
        "name": name.strip()
    }

    items.append(new_item)

    return jsonify({
        "message": "Item created successfully",
        "item": new_item
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
