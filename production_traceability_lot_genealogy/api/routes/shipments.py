from datetime import date
from decimal import Decimal
import math

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import GenealogyLinkModel, LotModel, SerialModel, ShipmentLineModel, ShipmentModel, db
from traceability.ids import is_non_empty_text, is_valid_uuid, new_uuid, normalize_uuid

shipments_bp = Blueprint("shipments", __name__, url_prefix="/api/v1/shipments")

MAX_NUMERIC_12_3 = Decimal("1000000000")
QUANTIZE_3DP = Decimal("0.001")


def _parse_positive_numeric_12_3(value: object) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or value <= 0:
        return None
    dec = Decimal(str(value))
    if abs(dec) >= MAX_NUMERIC_12_3:
        return None
    if dec != dec.quantize(QUANTIZE_3DP):
        return None
    return dec


@shipments_bp.route("", methods=["GET"])
def list_shipments():
    shipments = ShipmentModel.query.order_by(ShipmentModel.ship_id.asc()).all()
    return jsonify({
        "count": len(shipments),
        "shipments": [s.to_dict() for s in shipments],
    }), 200


@shipments_bp.route("/<string:ship_id>", methods=["GET"])
def get_shipment(ship_id: str):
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
    if not is_non_empty_text(customer_id, 64) or not isinstance(lines_data, list) or len(lines_data) == 0:
        return jsonify({"error": "Fields 'customer_id' (string) and non-empty 'lines' are required"}), 422

    ship_id = data.get("ship_id")
    if ship_id is None:
        norm_ship_id = f"SHIP-{new_uuid()[:8].upper()}"
    elif is_non_empty_text(ship_id, 64):
        norm_ship_id = ship_id.strip()
    else:
        return jsonify({"error": "Field 'ship_id' must be a non-empty string (max 64 chars)"}), 422

    if db.session.get(ShipmentModel, norm_ship_id):
        return jsonify({"error": f"Shipment {norm_ship_id} already exists"}), 409

    ship_date_val = None
    if data.get("ship_date") is not None:
        if not isinstance(data["ship_date"], str):
            return jsonify({"error": "Field 'ship_date' must be an ISO date string (YYYY-MM-DD)"}), 422
        try:
            ship_date_val = date.fromisoformat(data["ship_date"])
        except ValueError:
            return jsonify({"error": "Field 'ship_date' must be formatted as YYYY-MM-DD"}), 422

    # Phase 1: validate all lines before applying any inventory or serial status mutation
    validated_lines = []
    lots_by_id: dict[str, LotModel] = {}
    pending_lot_deductions: dict[str, Decimal] = {}
    seen_serials: dict[str, SerialModel] = {}

    for line in lines_data:
        if not isinstance(line, dict):
            return jsonify({"error": "Each line must be a JSON object"}), 422

        qty_dec = _parse_positive_numeric_12_3(line.get("qty"))
        lot_id = line.get("lot_id")
        serial_no = line.get("serial_no")

        if qty_dec is None:
            return jsonify({"error": "Each line requires 'qty' > 0 with at most 3 decimal places"}), 422
        if lot_id is None and serial_no is None:
            return jsonify({"error": "Each line requires 'lot_id' or 'serial_no'"}), 422

        norm_lot_id = None
        if lot_id is not None:
            if not is_valid_uuid(lot_id):
                return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
            norm_lot_id = normalize_uuid(lot_id, "lot_id")
            lot = lots_by_id.get(norm_lot_id) or db.session.get(LotModel, norm_lot_id)
            if not lot:
                return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404
            if lot.status == "hold":
                return jsonify({"error": f"Lot {norm_lot_id} is on hold and cannot be shipped"}), 409
            if lot.status == "consumed":
                return jsonify({"error": f"Lot {norm_lot_id} is already consumed and cannot be shipped"}), 409

            new_total = pending_lot_deductions.get(norm_lot_id, Decimal("0")) + qty_dec
            if Decimal(str(lot.quantity)) < new_total:
                return jsonify({"error": f"Insufficient quantity in lot {norm_lot_id}"}), 422

            lots_by_id[norm_lot_id] = lot
            pending_lot_deductions[norm_lot_id] = new_total

        norm_serial = None
        if serial_no is not None:
            if not is_non_empty_text(serial_no, 64):
                return jsonify({"error": "Field 'serial_no' must be a non-empty string"}), 422
            norm_serial = serial_no.strip()
            if norm_serial in seen_serials:
                return jsonify({"error": f"Serial {norm_serial} is listed more than once in this shipment"}), 409

            serial = db.session.get(SerialModel, norm_serial)
            if not serial:
                return jsonify({"error": f"Serial {norm_serial} not found"}), 404
            if serial.status != "produced":
                return jsonify({
                    "error": f"Serial {norm_serial} cannot be shipped (status: {serial.status})"
                }), 409
            seen_serials[norm_serial] = serial

        validated_lines.append((norm_lot_id, norm_serial, qty_dec))

    # Phase 2: apply inventory deductions, serial status updates, lines, and SHIP genealogy links atomically
    shipment = ShipmentModel(
        ship_id=norm_ship_id,
        customer_id=customer_id.strip(),
        ship_date=ship_date_val,
    )

    for norm_lot_id, total_deduction in pending_lot_deductions.items():
        lot = lots_by_id[norm_lot_id]
        remaining = Decimal(str(lot.quantity)) - total_deduction
        lot.quantity = remaining
        if remaining == Decimal("0"):
            lot.status = "consumed"

    for serial in seen_serials.values():
        serial.status = "shipped"

    for norm_lot_id, norm_serial, qty_dec in validated_lines:
        shipment.lines.append(
            ShipmentLineModel(lot_id=norm_lot_id, serial_no=norm_serial, qty=qty_dec)
        )

    try:
        db.session.add(shipment)
        db.session.flush()
        for norm_lot_id, norm_serial, qty_dec in validated_lines:
            db.session.add(
                GenealogyLinkModel(
                    link_type="SHIP",
                    parent_lot_id=norm_lot_id,
                    serial_no=norm_serial,
                    qty=qty_dec,
                )
            )
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Shipment {norm_ship_id} already exists or references invalid key"}), 409

    return jsonify(shipment.to_dict()), 201