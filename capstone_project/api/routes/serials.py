
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from api import db
from api.models.serial import Serial
from api.models.production_order import ProductionOrder


serials_bp = Blueprint(
    "serials",
    __name__,
    url_prefix="/api/v1/serials"
)


def is_valid_check_digit(serial_no):
    if not serial_no.isdigit() or len(serial_no) < 2:
        return False

    digits = [int(char) for char in serial_no[:-1]]
    expected_digit = sum(digits) % 10

    return int(serial_no[-1]) == expected_digit


@serials_bp.route("", methods=["POST"])
def create_serial():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 422

    serial_no = data.get("serial_no")
    item_id = data.get("item_id")
    po_id = data.get("po_id")

    if not serial_no or not item_id or not po_id:
        return jsonify({
            "error": "serial_no, item_id and po_id are required"
        }), 422

    serial_no = str(serial_no).strip()
    item_id = str(item_id).strip()
    po_id = str(po_id).strip()

    if not is_valid_check_digit(serial_no):
        return jsonify({"error": "Invalid serial number check digit"}), 422

    production_order = db.session.get(ProductionOrder, po_id)

    if production_order is None:
        return jsonify({"error": "Production order not found"}), 404

    if production_order.item_id != item_id:
        return jsonify({
            "error": "Serial item_id does not match production order"
        }), 422

    if db.session.get(Serial, serial_no):
        return jsonify({"error": "Serial number already exists"}), 422

    serial = Serial(
        serial_no=serial_no,
        item_id=item_id,
        po_id=po_id,
        produced_at=datetime.now(timezone.utc),
        status="produced"
    )

    try:
        db.session.add(serial)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({"serial_no": serial.serial_no}), 201
