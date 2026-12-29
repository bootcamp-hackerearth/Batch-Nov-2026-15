from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot, ProductionOrder

po_bp = Blueprint("production_orders", __name__, url_prefix="/api/v1/production-orders")


def _parse_decimal(value) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return Decimal(str(value)).quantize(Decimal("0.001"))
    except (InvalidOperation, ValueError):
        return None


def _parse_operation_seq(value) -> tuple[bool, int | None]:
    if value is None:
        return True, None
    if isinstance(value, (bool, float)):
        return False, None
    if isinstance(value, int):
        return (True, value) if value >= 1 else (False, None)
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return False, None
        try:
            parsed = int(stripped)
        except ValueError:
            return False, None
        return (True, parsed) if parsed >= 1 else (False, None)
    return False, None


@po_bp.get("")
def list_production_orders():
    with SessionLocal() as session:
        orders = session.scalars(select(ProductionOrder)).all()
        links = session.scalars(
            select(GenealogyLink)
            .where(GenealogyLink.link_type == "consume", GenealogyLink.po_id.isnot(None))
            .order_by(GenealogyLink.created_at.desc())
        ).all()
        consumed_by_po: dict[str, list[dict]] = {}
        lot_units = dict(session.execute(select(Lot.lot_id, Lot.unit)).all())
        for link in links:
            if link.po_id is None:
                continue
            entry = link.to_dict()
            entry["unit"] = lot_units.get(link.parent_lot_id or "", "")
            consumed_by_po.setdefault(link.po_id, []).append(entry)
        return jsonify({
            "count": len(orders),
            "production_orders": [o.to_dict() for o in orders],
            "consumed_by_po": consumed_by_po,
        }), 200


@po_bp.get("/<string:po_id>")
def get_production_order(po_id: str):
    with SessionLocal() as session:
        po = session.get(ProductionOrder, po_id)
        if not po:
            return jsonify({"error": "Not Found", "message": f"ProductionOrder '{po_id}' not found"}), 404
        return jsonify(po.to_dict()), 200


@po_bp.post("")
def create_production_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    item_id = str(data.get("item_id", "")).strip()
    qty_planned = _parse_decimal(data.get("qty_planned"))
    status = str(data.get("status", "planned")).strip().lower() or "planned"

    if not item_id:
        return jsonify({"error": "Validation Error", "message": "Field 'item_id' is required"}), 422
    if qty_planned is None or qty_planned <= Decimal("0"):
        return jsonify({"error": "Validation Error", "message": "Field 'qty_planned' must be > 0"}), 422
    if status not in ("planned", "in_progress"):
        return jsonify({"error": "Validation Error", "message": "Initial status must be 'planned' or 'in_progress'"}), 422

    po_id = str(data.get("po_id", "")).strip() or str(uuid4())
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with SessionLocal() as session:
        if session.get(ProductionOrder, po_id):
            return jsonify({"error": "Unprocessable Entity", "message": f"ProductionOrder '{po_id}' already exists"}), 422

        po = ProductionOrder(
            po_id=po_id,
            item_id=item_id,
            qty_planned=qty_planned,
            qty_good=Decimal("0.000"),
            status=status,
            started_at=now if status == "in_progress" else None,
        )
        session.add(po)
        try:
            session.commit()
            session.refresh(po)
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify(po.to_dict()), 201


@po_bp.post("/<string:po_id>/consume")
def consume_lots(po_id: str):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Bad Request", "message": "Request body must be valid JSON"}), 400

    items = data.get("consumptions")
    if items is None and "lot_id" in data:
        items = [{"lot_id": data["lot_id"], "qty": data.get("qty"), "operation_seq": data.get("operation_seq")}]

    if not isinstance(items, list) or not items:
        return jsonify({
            "error": "Validation Error",
            "message": "Provide a non-empty 'consumptions' list with 'lot_id' and 'qty'",
        }), 422

    with SessionLocal() as session:
        po = session.get(ProductionOrder, po_id)
        if not po:
            return jsonify({"error": "Not Found", "message": f"ProductionOrder '{po_id}' not found"}), 404

        if po.status == "completed":
            return jsonify({"error": "Conflict", "message": f"ProductionOrder '{po_id}' is already completed"}), 409

        updated_lots: list[dict] = []
        created_links: list[dict] = []

        for idx, entry in enumerate(items, start=1):
            if not isinstance(entry, dict):
                session.rollback()
                return jsonify({"error": "Validation Error", "message": f"Item {idx} must be an object"}), 422

            lot_id = str(entry.get("lot_id", "")).strip()
            qty = _parse_decimal(entry.get("qty"))
            op_seq_valid, parsed_op_seq = _parse_operation_seq(entry.get("operation_seq"))

            if not lot_id or qty is None or qty <= Decimal("0"):
                session.rollback()
                return jsonify({
                    "error": "Validation Error",
                    "rule": "R-01",
                    "message": f"Item {idx} requires valid 'lot_id' and positive 'qty'",
                }), 422

            if not op_seq_valid:
                session.rollback()
                return jsonify({
                    "error": "Validation Error",
                    "message": f"Item {idx} field 'operation_seq' must be a positive integer",
                }), 422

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
                    "message": f"Lot '{lot_id}' is on hold and cannot be consumed",
                }), 409

            if lot.status in ("consumed", "depleted") or lot.quantity < qty:
                session.rollback()
                return jsonify({
                    "error": "Unprocessable Entity",
                    "rule": "R-01",
                    "message": f"Lot '{lot_id}' has insufficient available quantity ({float(lot.quantity)} < {float(qty)})",
                }), 422

            lot.quantity = (lot.quantity - qty).quantize(Decimal("0.001"))
            if lot.quantity == Decimal("0.000"):
                lot.status = "consumed"

            link = GenealogyLink(
                link_id=str(uuid4()),
                link_type="consume",
                parent_lot_id=lot.lot_id,
                po_id=po.po_id,
                operation_seq=parsed_op_seq,
                qty=qty,
                reason=f"Consumed into {po.po_id}",
            )
            session.add(link)
            updated_lots.append(lot.to_dict())
            created_links.append(link.to_dict())

        if po.status == "planned":
            po.status = "in_progress"
            po.started_at = datetime.now(timezone.utc).replace(tzinfo=None)

        try:
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            return jsonify({"error": "Unprocessable Entity", "message": str(exc.orig)}), 422

        return jsonify({
            "production_order": po.to_dict(),
            "consumed_lots": updated_lots,
            "genealogy_links": created_links,
        }), 201