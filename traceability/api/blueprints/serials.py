import re
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot, ProductionOrder, Serial
from traceability.serials.serial import calculate_check_digit

serials_bp = Blueprint("serials", __name__, url_prefix="/api/v1/serials")

SERIAL_PATTERN = re.compile(r"^([A-Z0-9]+)-(\d{8})-(\d{6})-(\d)$")


def is_valid_serial_r08(serial_no: str) -> tuple[bool, str]:
    match = SERIAL_PATTERN.match(serial_no)
    if not match:
        return False, "Serial must match format PRODUCT-YYYYMMDD-NNNNNN-C"

    product_str, date_str, seq_str, check_char = match.groups()
    try:
        datetime.strptime(date_str, "%Y%m%d")
    except ValueError:
        return False, f"Invalid calendar date '{date_str}' in serial number"

    expected_digit = calculate_check_digit(f"{product_str}-{date_str}-{seq_str}")
    if int(check_char) != expected_digit:
        return False, f"Invalid modulo-10 check digit '{check_char}' (expected '{expected_digit}')"

    return True, ""


@serials_bp.get("")
def list_serials():
    with SessionLocal() as session:
        rows = session.scalars(select(Serial)).all()
        return jsonify({"count": len(rows), "serials": [s.to_dict() for s in rows]}), 200


@serials_bp.get("/<string:serial_no>")
def get_serial(serial_no: str):
    with SessionLocal() as session:
        serial = session.get(Serial, serial_no)
        if not serial:
            return jsonify({"error": "Not Found", "message": f"Serial '{serial_no}' not found"}), 404
        return jsonify(serial.to_dict()), 200


@serials_bp.post("")
def create_serial():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    serial_no = str(data.get("serial_no", "")).strip().upper()
    item_id = str(data.get("item_id", "")).strip()
    po_id = str(data.get("po_id", "")).strip()
    raw_lot_id = data.get("lot_id")
    lot_id = str(raw_lot_id).strip() if raw_lot_id is not None else ""
    lot_id = lot_id or None
    status = str(data.get("status", "in_stock")).strip().lower() or "in_stock"

    if not serial_no or not item_id or not po_id:
        return jsonify({
            "error": "Validation Error",
            "message": "Fields 'serial_no', 'item_id', and 'po_id' are required",
        }), 422

    # Enforce R-08: Format & modulo-10 check digit (shared helper)
    valid_serial, err_msg = is_valid_serial_r08(serial_no)
    if not valid_serial:
        return jsonify({
            "error": "Unprocessable Entity",
            "rule": "R-08",
            "message": err_msg,
        }), 422

    if status not in ("produced", "in_stock"):
        return jsonify({"error": "Validation Error", "message": "Initial status must be 'produced' or 'in_stock'"}), 422

    with SessionLocal() as session:
        if session.get(Serial, serial_no):
            return jsonify({"error": "Unprocessable Entity", "message": f"Duplicate serial_no '{serial_no}'"}), 422

        po = session.get(ProductionOrder, po_id)
        if not po:
            return jsonify({"error": "Not Found", "message": f"ProductionOrder '{po_id}' not found"}), 404

        if po.item_id != item_id:
            return jsonify({
                "error": "Unprocessable Entity",
                "message": (
                    f"Serial item_id '{item_id}' does not match "
                    f"ProductionOrder '{po_id}' item_id '{po.item_id}'"
                ),
            }), 422

        if lot_id:
            lot = session.get(Lot, lot_id)
            if not lot:
                return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404
            if lot.item_id != item_id:
                return jsonify({
                    "error": "Unprocessable Entity",
                    "message": (
                        f"Serial item_id '{item_id}' does not match "
                        f"lot '{lot_id}' item_id '{lot.item_id}'"
                    ),
                }), 422
            if lot.status == "hold":
                return jsonify({
                    "error": "Conflict",
                    "rule": "R-02",
                    "message": f"Lot '{lot_id}' is on hold and cannot be serialized",
                }), 409

        serial = Serial(
            serial_no=serial_no,
            item_id=item_id,
            po_id=po_id,
            lot_id=lot_id,
            status=status,
        )
        session.add(serial)
        session.flush()

        link = GenealogyLink(
            link_id=str(uuid4()),
            link_type="pack",
            parent_lot_id=lot_id,
            po_id=po_id,
            serial_no=serial_no,
            qty=Decimal("1.000"),
            reason=f"Serialized unit {serial_no} from PO {po_id}",
        )
        session.add(link)

        try:
            session.commit()
            session.refresh(serial)
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify({"serial": serial.to_dict(), "genealogy_link": link.to_dict()}), 201