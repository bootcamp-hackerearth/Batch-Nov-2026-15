from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import ProductionOrderModel, SerialModel, db
from traceability.serials.check_digit import validate_serial

serials_bp = Blueprint("serials", __name__, url_prefix="/api/v1/serials")


@serials_bp.route("", methods=["GET"])
def list_serials():
    serials = SerialModel.query.order_by(SerialModel.serial_no.asc()).all()
    return jsonify({"count": len(serials), "serials": [s.to_dict() for s in serials]}), 200


@serials_bp.route("", methods=["POST"])
def register_serial():
    data = request.get_json(silent=True) or {}
    serial_no = data.get("serial_no")
    item_id = data.get("item_id")
    po_id = data.get("po_id")

    if not serial_no or not item_id or not po_id:
        return jsonify({"error": "Fields 'serial_no', 'item_id', and 'po_id' are required"}), 422

    if not validate_serial(serial_no):
        return jsonify({"error": "Invalid serial format or check digit (R-08)"}), 422

    if not db.session.get(ProductionOrderModel, po_id):
        return jsonify({"error": f"Production order {po_id} not found"}), 404

    serial = SerialModel(serial_no=serial_no, item_id=item_id, po_id=po_id, status="produced")
    db.session.add(serial)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Serial {serial_no} already registered"}), 409

    return jsonify({"serial_no": serial.serial_no}), 201