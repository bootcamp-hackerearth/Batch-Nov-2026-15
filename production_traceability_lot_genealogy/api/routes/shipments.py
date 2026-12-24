from datetime import date
from decimal import Decimal
import math

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import LotModel, ShipmentLineModel, ShipmentModel, db
from traceability.ids import is_non_empty_text, is_valid_uuid, new_uuid, normalize_uuid

shipments_bp = Blueprint("shipments", __name__, url_prefix="/api/v1/shipments")


def _is_positive_number(value: object) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
        and value > 0
    )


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

    ship_date_val = None
    if data.get("ship_date") is not None:
        if not isinstance(data["ship_date"], str):
            return jsonify({"error": "Field 'ship_date' must be an ISO date string (YYYY-MM-DD)"}), 422
        try:
            ship_date_val = date.fromisoformat(data["ship_date"])
        except ValueError:
            return jsonify({"error": "Field 'ship_date' must be formatted as YYYY-MM-DD"}), 422

    shipment = ShipmentModel(
        ship_id=norm_ship_id,
        customer_id=customer_id.strip(),
        ship_date=ship_date_val,
    )

    for line in lines_data:
        if not isinstance(line, dict):
            db.session.rollback()
            return jsonify({"error": "Each line must be a JSON object"}), 422

        qty = line.get("qty")
        lot_id = line.get("lot_id")
        serial_no = line.get("serial_no")

        if not _is_positive_number(qty):
            db.session.rollback()
            return jsonify({"error": "Each line requires 'qty' > 0"}), 422
        if lot_id is None and serial_no is None:
            db.session.rollback()
            return jsonify({"error": "Each line requires 'lot_id' or 'serial_no'"}), 422

        norm_lot_id = None
        if lot_id is not None:
            if not is_valid_uuid(lot_id):
                db.session.rollback()
                return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
            norm_lot_id = normalize_uuid(lot_id, "lot_id")
            lot = db.session.get(LotModel, norm_lot_id)
            if not lot:
                db.session.rollback()
                return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404
            if lot.status == "hold":
                db.session.rollback()
                return jsonify({"error": f"Lot {norm_lot_id} is on hold and cannot be shipped"}), 409

            qty_dec = Decimal(str(qty))
            avail_dec = Decimal(str(lot.quantity))
            if avail_dec < qty_dec:
                db.session.rollback()
                return jsonify({"error": f"Insufficient quantity in lot {norm_lot_id}"}), 422

            remaining = avail_dec - qty_dec
            lot.quantity = remaining
            if remaining == Decimal("0"):
                lot.status = "consumed"

        norm_serial = None
        if serial_no is not None:
            if not is_non_empty_text(serial_no, 64):
                db.session.rollback()
                return jsonify({"error": "Field 'serial_no' must be a non-empty string"}), 422
            norm_serial = serial_no.strip()

        shipment.lines.append(
            ShipmentLineModel(lot_id=norm_lot_id, serial_no=norm_serial, qty=Decimal(str(qty)))
        )

    try:
        db.session.add(shipment)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Shipment {norm_ship_id} already exists or references invalid key"}), 409

    return jsonify(shipment.to_dict()), 201