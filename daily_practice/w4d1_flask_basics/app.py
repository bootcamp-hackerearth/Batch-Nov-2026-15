from flask import Flask, jsonify, request

app = Flask(__name__)

# Sample in-memory store for W4D1 guided practice
items = [
    {"id": 1, "name": "Steel Rod", "qty": 100},
    {"id": 2, "name": "Copper Coil", "qty": 50},
]


@app.get("/")
def hello():
    return jsonify({
        "status": "ok",
        "message": "Hello from Flask! W4D1 Basics running."
    }), 200


@app.get("/api/items")
def get_items():
    return jsonify({"count": len(items), "items": items}), 200


@app.get("/api/items/<int:item_id>")
def get_item(item_id: int):
    for item in items:
        if item["id"] == item_id:
            return jsonify(item), 200
    return jsonify({"error": f"Item with id {item_id} not found"}), 404


@app.post("/api/items")
def create_item():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    name = str(data.get("name", "")).strip()
    qty = data.get("qty")

    if not name:
        return jsonify({"error": "Field 'name' is required and cannot be empty"}), 400

    if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
        return jsonify({"error": "Field 'qty' must be a positive integer"}), 400

    new_item = {
        "id": max((i["id"] for i in items), default=0) + 1,
        "name": name,
        "qty": qty,
    }
    items.append(new_item)
    return jsonify(new_item), 201


if __name__ == "__main__":
    app.run(debug=True, port=5000)