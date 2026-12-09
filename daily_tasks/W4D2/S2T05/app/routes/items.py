from flask import Blueprint, jsonify, request

items_bp = Blueprint("items", __name__, url_prefix="/api/items")

items = [
    {"id": 1, "name": "Steel Rod", "quantity": 100},
    {"id": 2, "name": "Copper Wire", "quantity": 50},
]


@items_bp.route("", methods=["GET"])
def get_items():
    return jsonify({"count": len(items), "items": items}), 200


@items_bp.route("/<int:item_id>", methods=["GET"])
def get_item_by_id(item_id):
    for item in items:
        if item["id"] == item_id:
            return jsonify(item), 200
    return jsonify({"error": f"Item {item_id} not found"}), 404


@items_bp.route("", methods=["POST"])
def create_item():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    name = str(data.get("name", "")).strip()
    quantity = data.get("quantity")

    if not name:
        return jsonify({"error": "Field 'name' is required"}), 422
    if not isinstance(quantity, (int, float)) or quantity <= 0:
        return jsonify({"error": "Field 'quantity' must be greater than 0"}), 422

    new_item = {"id": len(items) + 1, "name": name, "quantity": quantity}
    items.append(new_item)
    return jsonify(new_item), 201