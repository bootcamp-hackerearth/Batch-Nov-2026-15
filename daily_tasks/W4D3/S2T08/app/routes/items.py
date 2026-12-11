from flask import Blueprint, jsonify, request
from app.validators import validate_item_payload

items_bp = Blueprint("items", __name__, url_prefix="/api/items")

items = [
    {"id": 1, "name": "Steel Rod", "quantity": 100, "status": "available"},
    {"id": 2, "name": "Copper Wire", "quantity": 50, "status": "available"},
]
next_id = 3


def find_item(item_id):
    return next((item for item in items if item["id"] == item_id), None)


@items_bp.route("", methods=["GET"])
def list_items():
    return jsonify({"count": len(items), "items": items}), 200


@items_bp.route("/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": f"Item {item_id} not found"}), 404
    return jsonify(item), 200


@items_bp.route("", methods=["POST"])
def create_item():
    global next_id
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    errors = validate_item_payload(data, partial=False)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 422

    new_item = {
        "id": next_id,
        "name": data["name"].strip(),
        "quantity": data["quantity"],
        "status": data.get("status", "available"),
    }
    next_id += 1
    items.append(new_item)
    return jsonify(new_item), 201


@items_bp.route("/<int:item_id>", methods=["PUT"])
def replace_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": f"Item {item_id} not found"}), 404

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    errors = validate_item_payload(data, partial=False)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 422

    item["name"] = data["name"].strip()
    item["quantity"] = data["quantity"]
    item["status"] = data.get("status", "available")
    return jsonify(item), 200


@items_bp.route("/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": f"Item {item_id} not found"}), 404

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    errors = validate_item_payload(data, partial=True)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 422

    # Business rule example: cannot put an already consumed item on hold
    if item["status"] == "consumed" and data.get("status") == "hold":
        return jsonify({"error": "Cannot place a consumed item on hold"}), 409

    if "name" in data:
        item["name"] = data["name"].strip()
    if "quantity" in data:
        item["quantity"] = data["quantity"]
    if "status" in data:
        item["status"] = data["status"]

    return jsonify(item), 200


@items_bp.route("/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": f"Item {item_id} not found"}), 404

    items.remove(item)
    return jsonify({"message": f"Item {item_id} deleted"}), 200