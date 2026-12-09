
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary storage for lots
lots = []


# 1. Hello route
@app.route("/")
def home():
    return "Hello, Flask!"


# 2. GET endpoint - Retrieve all lots
@app.route("/lots", methods=["GET"])
def get_lots():
    return jsonify(lots), 200


# 3. POST endpoint - Create a new lot
@app.route("/lots", methods=["POST"])
def create_lot():

    # Read JSON data
    data = request.get_json(silent=True)

    # Validate JSON input
    if not isinstance(data, dict):
        return jsonify({
            "error": "Valid JSON object is required"
        }), 400

    # Get values
    lot_id = data.get("lot_id")
    item_id = data.get("item_id")
    quantity = data.get("quantity")

    # Check required fields
    if not lot_id or not item_id or quantity is None:
        return jsonify({
            "error": "lot_id, item_id and quantity are required"
        }), 400

    # Validate quantity
    if (isinstance(quantity, bool)
            or not isinstance(quantity, (int, float))
            or quantity <= 0):
        return jsonify({
            "error": "Quantity must be a positive number"
        }), 400

    # Create lot
    lot = {
        "lot_id": lot_id,
        "item_id": item_id,
        "quantity": quantity
    }

    lots.append(lot)

    return jsonify({
        "message": "Lot created successfully",
        "lot": lot
    }), 201


# Run Flask application
if __name__ == "__main__":
    app.run(debug=True)
