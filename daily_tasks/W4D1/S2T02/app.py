from flask import Flask, jsonify, request

app = Flask(__name__)

# Simple in-memory store for this guided exercise
items = [
    {"id": 1, "name": "Steel Rod", "quantity": 100},
    {"id": 2, "name": "Copper Wire", "quantity": 50},
]


@app.route("/hello", methods=["GET"])
def hello():
    return jsonify({"message": "Hello from Flask!", "status": "running"}), 200


@app.route("/api/items", methods=["GET"])
def get_items():
    return jsonify({"count": len(items), "items": items}), 200


@app.route("/api/items/<int:item_id>", methods=["GET"])
def get_item_by_id(item_id):
    for item in items:
        if item["id"] == item_id:
            return jsonify(item), 200
    return jsonify({"error": f"Item {item_id} not found"}), 404


@app.route("/api/items", methods=["POST"])
def create_item():
    # 1. Ensure the client sent valid JSON
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # 2. Validate required fields and types
    name = str(data.get("name", "")).strip()
    quantity = data.get("quantity")

    if not name:
        return jsonify({"error": "Field 'name' is required and cannot be empty"}), 422

    if not isinstance(quantity, (int, float)) or quantity <= 0:
        return jsonify({"error": "Field 'quantity' must be a number greater than 0"}), 422

    # 3. Save and return 201 Created
    new_item = {
        "id": len(items) + 1,
        "name": name,
        "quantity": quantity,
    }
    items.append(new_item)
    return jsonify(new_item), 201


if __name__ == "__main__":
    app.run(debug=True)