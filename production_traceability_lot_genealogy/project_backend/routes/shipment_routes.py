
from flask import Blueprint, request, jsonify

from services.shipment_service import (
    create_shipment,
    create_bulk_lot_shipment,
    get_all_shipments,
    get_shipment_by_id,
    get_shipment_lines
)

shipment_bp = Blueprint(
    "shipments",
    __name__,
    url_prefix="/api/shipments"
)


def shipment_to_dict(shipment):
    lines = get_shipment_lines(shipment.ship_id)

    return {
        "ship_id": shipment.ship_id,
        "customer_id": shipment.customer_id,
        "ship_date": shipment.ship_date.isoformat(),
        "lines": [
            {
                "line_id": line.line_id,
                "serial_no": line.serial_no,
                "lot_id": line.lot_id,
                "qty": float(line.qty)
            }
            for line in lines
        ]
    }


@shipment_bp.route("/serial", methods=["POST"])
def create_serial_shipment_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        shipment = create_shipment(
            customer_id=data.get("customer_id"),
            serial_numbers=data.get("serial_numbers"),
            ship_date=data.get("ship_date")
        )

        return jsonify({
            "message": "Serial shipment created successfully",
            "shipment": shipment_to_dict(shipment)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@shipment_bp.route("/bulk-lot", methods=["POST"])
def create_bulk_lot_shipment_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        shipment = create_bulk_lot_shipment(
            customer_id=data.get("customer_id"),
            lot_id=data.get("lot_id"),
            quantity=data.get("quantity"),
            ship_date=data.get("ship_date")
        )

        return jsonify({
            "message": "Bulk lot shipment created successfully",
            "shipment": shipment_to_dict(shipment)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@shipment_bp.route("", methods=["GET"])
def list_shipments_route():
    shipments = get_all_shipments()

    return jsonify([
        shipment_to_dict(shipment)
        for shipment in shipments
    ]), 200


@shipment_bp.route("/<string:ship_id>", methods=["GET"])
def get_shipment_route(ship_id):
    try:
        shipment = get_shipment_by_id(ship_id)

        return jsonify(
            shipment_to_dict(shipment)
        ), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404
