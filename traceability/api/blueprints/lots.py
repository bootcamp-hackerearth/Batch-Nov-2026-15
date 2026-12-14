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


@lots_bp.post("/<string:lot_id>/hold")
def hold_lot(lot_id: str):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    reason = str(data.get("reason", "")).strip()
    qa_ref = str(data.get("qa_ref", "")).strip() or None
    if not reason:
        return jsonify({
            "error": "Validation Error",
            "rule": "F-08",
            "message": "Field 'reason' is required when placing a lot on QA hold",
        }), 422

    with SessionLocal() as session:
        lot = session.get(Lot, lot_id)
        if not lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        if lot.status == "hold":
            return jsonify({"error": "Conflict", "message": f"Lot '{lot_id}' is already on hold"}), 409

        if lot.status in ("consumed", "depleted") or lot.quantity <= Decimal("0"):
            return jsonify({
                "error": "Conflict",
                "message": f"Lot '{lot_id}' has status '{lot.status}' and cannot be placed on hold",
            }), 409

        lot.status = "hold"
        session.commit()
        session.refresh(lot)

        return jsonify({
            "lot": lot.to_dict(),
            "hold_reason": reason,
            "qa_ref": qa_ref,
        }), 200


@lots_bp.post("/<string:lot_id>/release")
def release_lot(lot_id: str):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    qa_approval_ref = str(data.get("qa_approval_ref", "")).strip()
    if not qa_approval_ref:
        return jsonify({
            "error": "Validation Error",
            "rule": "F-08",
            "message": "Field 'qa_approval_ref' is required to release a lot from QA hold",
        }), 422

    with SessionLocal() as session:
        lot = session.get(Lot, lot_id)
        if not lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        if lot.status != "hold":
            return jsonify({
                "error": "Conflict",
                "message": f"Lot '{lot_id}' is not on hold (current status: '{lot.status}')",
            }), 409

        lot.status = "released"
        session.commit()
        session.refresh(lot)

        return jsonify({
            "lot": lot.to_dict(),
            "qa_approval_ref": qa_approval_ref,
        }), 200


@lots_bp.post("/merge")
def merge_lots():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    raw_ids = data.get("source_lot_ids")
    if not isinstance(raw_ids, list) or len(raw_ids) < 2:
        return jsonify({
            "error": "Unprocessable Entity",
            "rule": "F-04",
            "message": "Field 'source_lot_ids' must contain at least 2 distinct lot IDs",
        }), 422

    source_ids = [str(lid).strip() for lid in raw_ids if str(lid).strip()]
    if len(source_ids) < 2 or len(set(source_ids)) != len(source_ids):
        return jsonify({
            "error": "Unprocessable Entity",
            "rule": "F-04",
            "message": "All 'source_lot_ids' must be non-empty and distinct",
        }), 422

    target_lot_id = str(data.get("target_lot_id", "")).strip() or str(uuid4())
    target_lot_no = str(data.get("lot_number", "")).strip() or f"MERGE-{target_lot_id[:8].upper()}"
    reason = str(data.get("reason", "Merged compatible lots")).strip()

    with SessionLocal() as session:
        if session.get(Lot, target_lot_id):
            return jsonify({
                "error": "Unprocessable Entity",
                "message": f"Target lot_id '{target_lot_id}' already exists",
            }), 422

        source_lots: list[Lot] = []
        for sid in source_ids:
            lot = session.get(Lot, sid)
            if not lot:
                return jsonify({"error": "Not Found", "message": f"Source lot '{sid}' not found"}), 404
            source_lots.append(lot)

        # Enforce R-02: No held lots can be merged
        for lot in source_lots:
            if lot.status == "hold":
                return jsonify({
                    "error": "Conflict",
                    "rule": "R-02",
                    "message": f"Source lot '{lot.lot_id}' is on hold and cannot be merged",
                }), 409
            if lot.status in ("consumed", "depleted") or lot.quantity <= Decimal("0"):
                return jsonify({
                    "error": "Conflict",
                    "message": f"Source lot '{lot.lot_id}' has status '{lot.status}' and cannot be merged",
                }), 409

        # Enforce R-04: Merged lots must share the same item_id and supplier_id
        first = source_lots[0]
        for lot in source_lots[1:]:
            if lot.item_id != first.item_id or lot.supplier_id != first.supplier_id:
                return jsonify({
                    "error": "Unprocessable Entity",
                    "rule": "R-04",
                    "message": (
                        f"Cannot merge lots with mismatched item_id/supplier_id: "
                        f"({first.item_id}, {first.supplier_id}) vs ({lot.item_id}, {lot.supplier_id})"
                    ),
                }), 422

        total_qty = sum((lot.quantity for lot in source_lots), Decimal("0.000")).quantize(Decimal("0.001"))

        merged_lot = Lot(
            lot_id=target_lot_id,
            item_id=first.item_id,
            lot_number=target_lot_no,
            quantity=total_qty,
            unit=first.unit,
            status="available",
            supplier_id=first.supplier_id,
            supplier_lot_no=first.supplier_lot_no,
        )
        session.add(merged_lot)
        # Flush merged_lot first so fk_link_child_lot succeeds
        session.flush()

        created_links: list[dict] = []
        source_snapshots: list[dict] = []

        for src in source_lots:
            src_qty = src.quantity
            link = GenealogyLink(
                link_id=str(uuid4()),
                link_type="merge",
                parent_lot_id=src.lot_id,
                child_lot_id=merged_lot.lot_id,
                qty=src_qty,
                reason=reason,
            )
            session.add(link)
            created_links.append(link.to_dict())

            src.quantity = Decimal("0.000")
            src.status = "depleted"
            source_snapshots.append(src.to_dict())

        try:
            session.commit()
            session.refresh(merged_lot)
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify({
            "merged_lot": merged_lot.to_dict(),
            "source_lots": source_snapshots,
            "genealogy_links": created_links,
        }), 201
