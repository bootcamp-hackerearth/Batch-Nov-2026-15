from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import ProductionOrderModel, SerialModel, db
from traceability.ids import is_non_empty_text
from traceability.serials.check_digit import validate_serial

serials_bp = Blueprint("serials", __name__, url_prefix="/api/v1/serials")


@serials_bp.route("", methods=["GET"])
def list_serials():
    serials = SerialModel.query.order_by(SerialModel.serial_no.asc()).all()
    return jsonify({"count": len(serials), "serials": [s.to_dict() for s in serials]}), 200


@serials_bp.route("", methods=["POST"])
def register_serial():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    serial_no = data.get("serial_no")
    item_id = data.get("item_id")
    po_id = data.get("po_id")

    if not is_non_empty_text(serial_no, 64) or not is_non_empty_text(item_id, 64) or not is_non_empty_text(po_id, 64):
        return jsonify({"error": "Fields 'serial_no', 'item_id', and 'po_id' must be non-empty strings"}), 422

    clean_serial = serial_no.strip()
    clean_item = item_id.strip()
    clean_po = po_id.strip()

    if not validate_serial(clean_serial):
        return jsonify({"error": "Invalid serial format or check digit (R-08)"}), 422

    if not db.session.get(ProductionOrderModel, clean_po):
        return jsonify({"error": f"Production order {clean_po} not found"}), 404

    serial = SerialModel(serial_no=clean_serial, item_id=clean_item, po_id=clean_po, status="produced")
    db.session.add(serial)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Serial {clean_serial} already registered"}), 409

    return jsonify({"serial_no": serial.serial_no}), 201