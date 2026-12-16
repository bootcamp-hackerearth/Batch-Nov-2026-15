from flask import Blueprint, jsonify, request
from db.models import LotModel, ShipmentLineModel, ShipmentModel, db

shipments_bp = Blueprint("shipments", __name__, url_prefix="/api/v1/shipments")


@shipments_bp.route("", methods=["GET"])
def list_shipments():
    shipments = ShipmentModel.query.order_by(ShipmentModel.ship_id.asc()).all()
    return jsonify({
        "count": len(shipments),
        "shipments": [s.to_dict() for s in shipments],
    }), 200


@shipments_bp.route("/<int:ship_id>", methods=["GET"])
def get_shipment(ship_id: int):
    shipment = db.session.get(ShipmentModel, ship_id)
    if not shipment:
        return jsonify({"error": f"Shipment {ship_id} not found"}), 404
    return jsonify(shipment.to_dict()), 200


@shipments_bp.route("", methods=["POST"])
def create_shipment():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    customer_id = data.get("customer_id")
    lines_data = data.get("lines")
    if not customer_id or not isinstance(lines_data, list) or len(lines_data) == 0:
        return jsonify({"error": "Fields 'customer_id' and non-empty 'lines' are required"}), 422

    shipment = ShipmentModel(customer_id=customer_id)

    for line in lines_data:
        qty = line.get("qty")
        lot_id = line.get("lot_id")
        serial_no = line.get("serial_no")

        if isinstance(qty, bool) or not isinstance(qty, (int, float)) or qty <= 0:
            return jsonify({"error": "Each line requires 'qty' > 0"}), 422
        if lot_id is None and serial_no is None:
            return jsonify({"error": "Each line requires 'lot_id' or 'serial_no'"}), 422

        if lot_id is not None:
            lot = db.session.get(LotModel, lot_id)
            if not lot:
                return jsonify({"error": f"Lot {lot_id} not found"}), 404
            if lot.status == "hold":
                return jsonify({"error": f"Lot {lot_id} is on hold and cannot be shipped"}), 409
            if float(lot.quantity) < qty:
                return jsonify({"error": f"Insufficient quantity in lot {lot_id}"}), 422
            lot.quantity = float(lot.quantity) - qty

        shipment.lines.append(
            ShipmentLineModel(lot_id=lot_id, serial_no=serial_no, qty=qty)
        )

    db.session.add(shipment)
    db.session.commit()
    return jsonify(shipment.to_dict()), 201