
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request

from api import db
from api.models.shipment import Shipment
from api.models.shipment_line import ShipmentLine
from api.models.lot import Lot
from api.models.serial import Serial


shipments_bp = Blueprint(
    "shipments",
    __name__,
    url_prefix="/api/v1/shipments"
)


@shipments_bp.route("", methods=["POST"])
def create_shipment():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 422

    ship_id = data.get("ship_id")
    customer_id = data.get("customer_id")
    lines = data.get("lines")

    if not ship_id or not customer_id or not isinstance(lines, list) or not lines:
        return jsonify({
            "error": "ship_id, customer_id and non-empty lines are required"
        }), 422

    ship_id = str(ship_id).strip()
    customer_id = str(customer_id).strip()

    if not ship_id or not customer_id:
        return jsonify({"error": "ship_id and customer_id cannot be empty"}), 422

    if db.session.get(Shipment, ship_id):
        return jsonify({"error": "Shipment already exists"}), 422

    validated_lines = []

    for line in lines:
        if not isinstance(line, dict):
            return jsonify({"error": "Each line must be a JSON object"}), 422

        serial_no = line.get("serial_no")
        lot_id = line.get("lot_id")
        raw_qty = line.get("qty")

        if (not serial_no and not lot_id) or raw_qty is None:
            return jsonify({
                "error": "Each line requires serial_no or lot_id and qty"
            }), 422

        if serial_no and lot_id:
            return jsonify({
                "error": "A line cannot contain both serial_no and lot_id"
            }), 422

        try:
            qty = Decimal(str(raw_qty))
        except (InvalidOperation, ValueError):
            return jsonify({"error": "Invalid line quantity"}), 422

        if not qty.is_finite() or qty <= 0 or qty.as_tuple().exponent < -3:
            return jsonify({
                "error": "Line quantity must be positive with at most 3 decimal places"
            }), 422

        lot = None
        serial = None

        if lot_id:
            lot = db.session.get(Lot, lot_id)

            if lot is None:
                return jsonify({"error": "Lot not found"}), 404

            if lot.status == "hold":
                return jsonify({
                    "error": "A shipment cannot contain a lot on hold"
                }), 409

            if qty > Decimal(str(lot.quantity)):
                return jsonify({
                    "error": "Shipment quantity exceeds available lot quantity"
                }), 422

        if serial_no:
            serial = db.session.get(Serial, str(serial_no))

            if serial is None:
                return jsonify({"error": "Serial not found"}), 404

            if serial.status != "produced":
                return jsonify({
                    "error": "Serial is not available for shipment"
                }), 409

        validated_lines.append({
            "serial_no": serial.serial_no if serial else None,
            "lot_id": lot.lot_id if lot else None,
            "qty": qty
        })

    shipment = Shipment(
        ship_id=ship_id,
        customer_id=customer_id,
        ship_date=date.today()
    )

    try:
        db.session.add(shipment)
        db.session.flush()

        for line in validated_lines:
            shipment_line = ShipmentLine(
                ship_id=ship_id,
                serial_no=line["serial_no"],
                lot_id=line["lot_id"],
                qty=line["qty"]
            )
            db.session.add(shipment_line)

            if line["serial_no"]:
                serial = db.session.get(Serial, line["serial_no"])
                serial.status = "shipped"

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({"ship_id": shipment.ship_id}), 201
