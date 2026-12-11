from decimal import Decimal, InvalidOperation
from uuid import uuid4
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot

lots_bp = Blueprint("lots", __name__, url_prefix="/api/v1/lots")


def _parse_decimal(value) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return Decimal(str(value)).quantize(Decimal("0.001"))
    except (InvalidOperation, ValueError):
        return None


@lots_bp.get("")
def list_lots():
    with SessionLocal() as session:
        rows = session.scalars(select(Lot).order_by(Lot.received_at.desc())).all()
        return jsonify({"count": len(rows), "lots": [r.to_dict() for r in rows]}), 200


@lots_bp.get("/<string:lot_id>")
def get_lot(lot_id: str):
    with SessionLocal() as session:
        lot = session.get(Lot, lot_id)
        if not lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404
        return jsonify(lot.to_dict()), 200


@lots_bp.post("")
def create_lot():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    item_id = str(data.get("item_id", "")).strip()
    lot_number = str(data.get("lot_number", "")).strip()
    supplier_id = str(data.get("supplier_id", "")).strip()
    supplier_lot_no = str(data.get("supplier_lot_no", "")).strip()
    unit = str(data.get("unit", "KG")).strip() or "KG"
    status = str(data.get("status", "available")).strip().lower() or "available"
    qty = _parse_decimal(data.get("quantity"))

    if not item_id or not lot_number or not supplier_id or not supplier_lot_no:
        return jsonify({
            "error": "Validation Error",
            "message": "Fields 'item_id', 'lot_number', 'supplier_id', and 'supplier_lot_no' are required",
        }), 422

    if qty is None or qty <= Decimal("0"):
        return jsonify({
            "error": "Validation Error",
            "message": "Field 'quantity' must be a positive number (R-01)",
        }), 422

    if status not in ("available", "hold", "released"):
        return jsonify({
            "error": "Validation Error",
            "message": "Initial 'status' must be one of: available, hold, released",
        }), 422

    lot_id = str(data.get("lot_id", "")).strip() or str(uuid4())

    with SessionLocal() as session:
        # Enforce R-03: lot_number is unique per item_id and supplier_id
        existing = session.scalar(
            select(Lot).where(
                Lot.item_id == item_id,
                Lot.supplier_id == supplier_id,
                Lot.lot_number == lot_number,
            )
        )
        if existing:
            return jsonify({
                "error": "Unprocessable Entity",
                "rule": "R-03",
                "message": f"Duplicate lot_number '{lot_number}' for item '{item_id}' and supplier '{supplier_id}'",
            }), 422

        new_lot = Lot(
            lot_id=lot_id,
            item_id=item_id,
            lot_number=lot_number,
            quantity=qty,
            unit=unit,
            status=status,
            supplier_id=supplier_id,
            supplier_lot_no=supplier_lot_no,
        )
        session.add(new_lot)
        try:
            session.commit()
            session.refresh(new_lot)
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify(new_lot.to_dict()), 201


@lots_bp.post("/<string:lot_id>/split")
def split_lot(lot_id: str):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    parts = data.get("parts")
    if not isinstance(parts, list) or len(parts) < 2:
        return jsonify({
            "error": "Unprocessable Entity",
            "rule": "R-01",
            "message": "Field 'parts' must be a list of at least 2 child lot definitions",
        }), 422

    with SessionLocal() as session:
        parent = session.get(Lot, lot_id)
        if not parent:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        # Enforce R-02: Lots on hold cannot be split
        if parent.status == "hold":
            return jsonify({
                "error": "Conflict",
                "rule": "R-02",
                "message": f"Lot '{lot_id}' is on hold and cannot be split",
            }), 409

        if parent.status in ("consumed", "depleted") or parent.quantity <= Decimal("0"):
            return jsonify({
                "error": "Conflict",
                "message": f"Lot '{lot_id}' has status '{parent.status}' and cannot be split",
            }), 409

        parsed_parts: list[tuple[str, str, Decimal]] = []
        total_split_qty = Decimal("0.000")

        for idx, part in enumerate(parts, start=1):
            if not isinstance(part, dict):
                return jsonify({"error": "Unprocessable Entity", "message": "Each part must be an object"}), 422

            part_qty = _parse_decimal(part.get("quantity"))
            if part_qty is None or part_qty <= Decimal("0"):
                return jsonify({
                    "error": "Unprocessable Entity",
                    "rule": "R-01",
                    "message": f"Part {idx} quantity must be strictly positive",
                }), 422

            child_id = str(part.get("lot_id", "")).strip() or str(uuid4())
            child_lot_no = str(part.get("lot_number", "")).strip() or f"{parent.lot_number}-S{idx}"
            parsed_parts.append((child_id, child_lot_no, part_qty))
            total_split_qty += part_qty

        # Enforce R-01: Sum of child parts must equal exact parent quantity
        if total_split_qty != parent.quantity:
            return jsonify({
                "error": "Unprocessable Entity",
                "rule": "R-01",
                "message": (
                    f"Sum of split parts ({float(total_split_qty)}) does not equal "
                    f"parent lot quantity ({float(parent.quantity)})"
                ),
            }), 422

        created_children: list[dict] = []
        created_links: list[dict] = []

        for child_id, child_lot_no, part_qty in parsed_parts:
            child_lot = Lot(
                lot_id=child_id,
                item_id=parent.item_id,
                lot_number=child_lot_no,
                quantity=part_qty,
                unit=parent.unit,
                status="available",
                supplier_id=parent.supplier_id,
                supplier_lot_no=parent.supplier_lot_no,
            )
            session.add(child_lot)
            created_children.append(child_lot.to_dict())

        # Flush child lots to MySQL first so fk_link_child_lot succeeds
        session.flush()

        for child_id, _, part_qty in parsed_parts:
            link = GenealogyLink(
                link_id=str(uuid4()),
                link_type="split",
                parent_lot_id=parent.lot_id,
                child_lot_id=child_id,
                qty=part_qty,
                reason=f"Split from {parent.lot_number}",
            )
            session.add(link)
            created_links.append(link.to_dict())

        parent.quantity = Decimal("0.000")
        parent.status = "depleted"

        try:
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify({
            "parent_lot": parent.to_dict(),
            "child_lots": created_children,
            "genealogy_links": created_links,
        }), 201

