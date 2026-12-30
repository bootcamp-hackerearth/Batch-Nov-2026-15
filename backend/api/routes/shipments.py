
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request
from sqlalchemy import select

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
        return jsonify({
            "error": "ship_id and customer_id cannot be empty"
        }), 422

    if db.session.get(Shipment, ship_id):
        return jsonify({"error": "Shipment already exists"}), 422

    validated_lines = []
    lot_totals = {}
    seen_serials = set()

    # Validate every shipment line before changing inventory.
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

        if lot_id:
            lot_id = str(lot_id).strip()

            if not lot_id:
                return jsonify({"error": "lot_id cannot be empty"}), 422

            lot_totals[lot_id] = lot_totals.get(
                lot_id, Decimal("0")
            ) + qty

            validated_lines.append({
                "serial_no": None,
                "lot_id": lot_id,
                "qty": qty
            })

        else:
            serial_no = str(serial_no).strip()

            if not serial_no:
                return jsonify({"error": "serial_no cannot be empty"}), 422

            if serial_no in seen_serials:
                return jsonify({
                    "error": "A serial number cannot appear more than once"
                }), 422

            seen_serials.add(serial_no)

            serial = db.session.execute(
                select(Serial)
                .where(Serial.serial_no == serial_no)
                .with_for_update()
            ).scalar_one_or_none()

            if serial is None:
                return jsonify({"error": "Serial not found"}), 404

            if serial.status != "produced":
                return jsonify({
                    "error": "Serial is not available for shipment"
                }), 409

            validated_lines.append({
                "serial_no": serial.serial_no,
                "lot_id": None,
                "qty": qty
            })

    # Lock and validate each lot, including combined quantities.
    locked_lots = {}

    for lot_id, total_qty in lot_totals.items():
        lot = db.session.execute(
            select(Lot)
            .where(Lot.lot_id == lot_id)
            .with_for_update()
        ).scalar_one_or_none()

        if lot is None:
            return jsonify({"error": "Lot not found"}), 404

        if lot.status == "hold":
            return jsonify({
                "error": "A shipment cannot contain a lot on hold"
            }), 409

        if lot.status == "consumed":
            return jsonify({
                "error": "A consumed lot cannot be shipped"
            }), 409

        if lot.status not in ("available", "released"):
            return jsonify({
                "error": "Lot is not available for shipment"
            }), 409

        if total_qty > Decimal(str(lot.quantity)):
            return jsonify({
                "error": "Shipment quantity exceeds available lot quantity"
            }), 422

        locked_lots[lot_id] = lot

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

        # Deduct the total shipped quantity from each lot.
        for lot_id, total_qty in lot_totals.items():
            lot = locked_lots[lot_id]
            remaining_qty = Decimal(str(lot.quantity)) - total_qty

            lot.quantity = remaining_qty

            if remaining_qty == 0:
                lot.status = "consumed"

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({"ship_id": shipment.ship_id}), 201
