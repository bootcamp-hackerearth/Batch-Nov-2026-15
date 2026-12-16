
from flask import Blueprint, request, jsonify

from services.serial_service import (
    create_serials,
    register_serial,
    get_all_serials,
    get_serial_by_number,
    search_serials
)


serial_bp = Blueprint(
    "serials",
    __name__,
    url_prefix="/api/serials"
)


def serial_to_dict(serial):
    return {
        "serial_no": serial.serial_no,
        "po_id": serial.po_id,
        "item_id": serial.item_id,
        "produced_at": serial.produced_at.isoformat(),
        "status": serial.status,
        "shipped": serial.shipped
    }


# Generate multiple serials
@serial_bp.route("/generate", methods=["POST"])
def generate_serials_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON object is required"
            }), 400

        serials = create_serials(
            po_id=data.get("po_id"),
            product_code=data.get("product_code"),
            production_date=data.get("production_date"),
            quantity=data.get("quantity")
        )

        return jsonify({
            "message": "Serials generated successfully",
            "serials": [
                serial_to_dict(serial)
                for serial in serials
            ]
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# Manual serial registration
@serial_bp.route("/register", methods=["POST"])
def manual_register_serial():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON object is required"
            }), 400

        serial = register_serial(
            serial_no=data.get("serial_no"),
            po_id=data.get("po_id")
        )

        return jsonify({
            "message": "Serial registered successfully",
            "serial": serial_to_dict(serial)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# View all serials
@serial_bp.route("", methods=["GET"])
def list_serials():
    serials = get_all_serials()

    return jsonify([
        serial_to_dict(serial)
        for serial in serials
    ]), 200


# Search serials
@serial_bp.route("/search", methods=["GET"])
def search_serial():
    try:
        search_term = request.args.get("q", "")

        serials = search_serials(search_term)

        return jsonify([
            serial_to_dict(serial)
            for serial in serials
        ]), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# View serial by serial number
@serial_bp.route("/<string:serial_no>", methods=["GET"])
def get_serial(serial_no):
    try:
        serial = get_serial_by_number(serial_no)

        return jsonify(serial_to_dict(serial)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404
