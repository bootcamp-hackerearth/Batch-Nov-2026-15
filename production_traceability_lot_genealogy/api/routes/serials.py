from decimal import Decimal

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import GenealogyLinkModel, ProductionOrderModel, SerialModel, db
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

    operation_seq = data.get("operation_seq")
    if operation_seq is not None and (
        isinstance(operation_seq, bool)
        or not isinstance(operation_seq, int)
        or operation_seq < 1
    ):
        return jsonify({"error": "Field 'operation_seq' must be a positive integer or null"}), 422

    clean_serial = serial_no.strip()
    clean_item = item_id.strip()
    clean_po = po_id.strip()

    if not validate_serial(clean_serial):
        return jsonify({"error": "Invalid serial format or check digit (R-08)"}), 422

    if not db.session.get(ProductionOrderModel, clean_po):
        return jsonify({"error": f"Production order {clean_po} not found"}), 404

    serial = SerialModel(
        serial_no=clean_serial,
        item_id=clean_item,
        po_id=clean_po,
        status="produced",
    )
    try:
        db.session.add(serial)
        db.session.flush()
        db.session.add(
            GenealogyLinkModel(
                link_type="PRODUCE",
                po_id=clean_po,
                operation_seq=operation_seq,
                serial_no=clean_serial,
                qty=Decimal("1"),
            )
        )
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Serial {clean_serial} already registered"}), 409

    return jsonify({"serial_no": serial.serial_no}), 201