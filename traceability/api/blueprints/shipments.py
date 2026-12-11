from decimal import Decimal, InvalidOperation
from uuid import uuid4
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot, Serial, Shipment, ShipmentLine

shipments_bp = Blueprint("shipments", __name__, url_prefix="/api/v1/shipments")


def _parse_decimal(value) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return Decimal(str(value)).quantize(Decimal("0.001"))
    except (InvalidOperation, ValueError):
        return None


@shipments_bp.get("")
def list_shipments():
    with SessionLocal() as session:
        rows = session.scalars(select(Shipment)).all()
        return jsonify({"count": len(rows), "shipments": [s.to_dict() for s in rows]}), 200


@shipments_bp.get("/<string:ship_id>")
def get_shipment(ship_id: str):
    with SessionLocal() as session:
        shipment = session.get(Shipment, ship_id)
        if not shipment:
            return jsonify({"error": "Not Found", "message": f"Shipment '{ship_id}' not found"}), 404
        lines = session.scalars(select(ShipmentLine).where(ShipmentLine.ship_id == ship_id)).all()
        return jsonify({"shipment": shipment.to_dict(), "lines": [ln.to_dict() for ln in lines]}), 200


@shipments_bp.post("")
def create_shipment():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    customer_id = str(data.get("customer_id", "")).strip()
    lines = data.get("lines")
    ship_id = str(data.get("ship_id", "")).strip() or str(uuid4())

    if not customer_id:
        return jsonify({"error": "Validation Error", "message": "Field 'customer_id' is required"}), 422
    if not isinstance(lines, list) or not lines:
        return jsonify({"error": "Validation Error", "message": "Field 'lines' must be a non-empty list"}), 422

    with SessionLocal() as session:
        if session.get(Shipment, ship_id):
            return jsonify({"error": "Unprocessable Entity", "message": f"Duplicate ship_id '{ship_id}'"}), 422

        shipment = Shipment(ship_id=ship_id, customer_id=customer_id)
        session.add(shipment)
        # Flush shipment first so fk_shipline_shipment succeeds
        session.flush()

        created_lines: list[ShipmentLine] = []
        created_links: list[dict] = []

        for idx, item in enumerate(lines, start=1):
            if not isinstance(item, dict):
                session.rollback()
                return jsonify({"error": "Validation Error", "message": f"Line {idx} must be an object"}), 422

            serial_no = str(item.get("serial_no", "")).strip().upper() or None
            lot_id = str(item.get("lot_id", "")).strip() or None

            if not serial_no and not lot_id:
                session.rollback()
                return jsonify({
                    "error": "Validation Error",
                    "message": f"Line {idx} must specify either 'serial_no' or 'lot_id'",
                }), 422

            if serial_no:
                serial = session.get(Serial, serial_no)
                if not serial:
                    session.rollback()
                    return jsonify({"error": "Not Found", "message": f"Serial '{serial_no}' not found"}), 404

                if serial.status in ("shipped", "recalled", "scrapped"):
                    session.rollback()
                    return jsonify({
                        "error": "Conflict",
                        "message": f"Serial '{serial_no}' has status '{serial.status}' and cannot be shipped",
                    }), 409

                if serial.lot_id:
                    linked_lot = session.get(Lot, serial.lot_id)
                    if linked_lot and linked_lot.status == "hold":
                        session.rollback()
                        return jsonify({
                            "error": "Conflict",
                            "rule": "R-02",
                            "message": f"Serial '{serial_no}' belongs to held lot '{linked_lot.lot_id}'",
                        }), 409

                serial.status = "shipped"
                qty = Decimal("1.000")
                line = ShipmentLine(ship_id=ship_id, serial_no=serial.serial_no, lot_id=serial.lot_id, qty=qty)
                link = GenealogyLink(
                    link_id=str(uuid4()),
                    link_type="ship",
                    parent_lot_id=serial.lot_id,
                    serial_no=serial.serial_no,
                    qty=qty,
                    reason=f"Shipped serial {serial.serial_no} to {customer_id} ({ship_id})",
                )
                session.add(line)
                session.add(link)
                created_lines.append(line)
                created_links.append(link.to_dict())
            else:
                lot = session.get(Lot, lot_id)
                if not lot:
                    session.rollback()
                    return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

                # Enforce R-02: Blocked if lot is on QA hold
                if lot.status == "hold":
                    session.rollback()
                    return jsonify({
                        "error": "Conflict",
                        "rule": "R-02",
                        "message": f"Lot '{lot_id}' is on hold and cannot be shipped",
                    }), 409

                qty = _parse_decimal(item.get("qty"))
                if qty is None or qty <= Decimal("0") or lot.quantity < qty:
                    session.rollback()
                    return jsonify({
                        "error": "Unprocessable Entity",
                        "rule": "R-01",
                        "message": f"Invalid or insufficient quantity for lot '{lot_id}' (available: {float(lot.quantity)})",
                    }), 422

                lot.quantity = (lot.quantity - qty).quantize(Decimal("0.001"))
                if lot.quantity == Decimal("0.000"):
                    lot.status = "depleted"

                line = ShipmentLine(ship_id=ship_id, lot_id=lot.lot_id, qty=qty)
                link = GenealogyLink(
                    link_id=str(uuid4()),
                    link_type="ship",
                    parent_lot_id=lot.lot_id,
                    qty=qty,
                    reason=f"Shipped lot {lot.lot_id} to {customer_id} ({ship_id})",
                )
                session.add(line)
                session.add(link)
                created_lines.append(line)
                created_links.append(link.to_dict())

        try:
            session.commit()
            for ln in created_lines:
                session.refresh(ln)
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify({
            "shipment": shipment.to_dict(),
            "lines": [ln.to_dict() for ln in created_lines],
            "genealogy_links": created_links,
        }), 201
