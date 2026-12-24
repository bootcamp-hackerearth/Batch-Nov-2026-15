from datetime import datetime, timezone
from decimal import Decimal
import math

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import GenealogyLinkModel, LotModel, ProductionOrderModel, db
from traceability.ids import is_non_empty_text, is_valid_uuid, new_uuid, normalize_uuid

po_bp = Blueprint("production_orders", __name__, url_prefix="/api/v1/production-orders")


def _is_valid_number(value: object, allow_zero: bool = False) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if not math.isfinite(value):
        return False
    return value >= 0 if allow_zero else value > 0


@po_bp.route("", methods=["GET"])
def list_production_orders():
    orders = ProductionOrderModel.query.order_by(ProductionOrderModel.po_id.asc()).all()
    return jsonify({
        "count": len(orders),
        "production_orders": [po.to_dict() for po in orders],
    }), 200


@po_bp.route("/<string:po_id>", methods=["GET"])
def get_production_order(po_id: str):
    po = db.session.get(ProductionOrderModel, po_id)
    if not po:
        return jsonify({"error": f"Production order {po_id} not found"}), 404
    return jsonify(po.to_dict()), 200


@po_bp.route("", methods=["POST"])
def create_production_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    required = ("item_id", "qty_planned")
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 422

    item_id = data["item_id"]
    if not is_non_empty_text(item_id, 64):
        return jsonify({"error": "Field 'item_id' must be a non-empty string (max 64 chars)"}), 422

    po_id = data.get("po_id")
    if po_id is None:
        norm_po_id = f"PO-{new_uuid()[:8].upper()}"
    elif is_non_empty_text(po_id, 64):
        norm_po_id = po_id.strip()
    else:
        return jsonify({"error": "Field 'po_id' must be a non-empty string (max 64 chars)"}), 422

    qty_planned = data["qty_planned"]
    if not _is_valid_number(qty_planned, allow_zero=False):
        return jsonify({"error": "Field 'qty_planned' must be a number > 0"}), 422

    qty_good = data.get("qty_good", 0)
    if not _is_valid_number(qty_good, allow_zero=True):
        return jsonify({"error": "Field 'qty_good' must be a number >= 0"}), 422

    po = ProductionOrderModel(
        po_id=norm_po_id,
        item_id=item_id.strip(),
        qty_planned=Decimal(str(qty_planned)),
        qty_good=Decimal(str(qty_good)),
    )
    try:
        db.session.add(po)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"Production order {norm_po_id} already exists"}), 409

    return jsonify(po.to_dict()), 201


@po_bp.route("/<string:po_id>", methods=["PATCH"])
def update_production_order(po_id: str):
    po = db.session.get(ProductionOrderModel, po_id)
    if not po:
        return jsonify({"error": f"Production order {po_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    if "qty_good" in data:
        qty_good = data["qty_good"]
        if not _is_valid_number(qty_good, allow_zero=True):
            return jsonify({"error": "Field 'qty_good' must be a number >= 0"}), 422
        po.qty_good = Decimal(str(qty_good))

    if data.get("mark_finished") is True and po.finished_at is None:
        po.finished_at = datetime.now(timezone.utc)

    db.session.commit()
    return jsonify(po.to_dict()), 200


@po_bp.route("/<string:po_id>/consume", methods=["POST"])
def consume_lot_for_po(po_id: str):
    po = db.session.get(ProductionOrderModel, po_id)
    if not po:
        return jsonify({"error": f"Production order {po_id} not found"}), 404

    data = request.get_json(silent=True) or {}
    lot_id = data.get("lot_id")
    operation_seq = data.get("operation_seq")
    qty = data.get("qty")

    if not lot_id or not _is_valid_number(qty, allow_zero=False):
        return jsonify({"error": "Fields 'lot_id' and positive 'qty' are required"}), 422
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    if operation_seq is not None and (isinstance(operation_seq, bool) or not isinstance(operation_seq, int)):
        return jsonify({"error": "Field 'operation_seq' must be an integer or null"}), 422

    norm_lot_id = normalize_uuid(lot_id, "lot_id")
    lot = db.session.get(LotModel, norm_lot_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404
    if lot.status == "hold":
        return jsonify({"error": f"Lot {norm_lot_id} is on hold and cannot be consumed"}), 409
    if lot.status == "consumed":
        return jsonify({"error": f"Lot {norm_lot_id} is already consumed"}), 409

    qty_dec = Decimal(str(qty))
    avail_dec = Decimal(str(lot.quantity))
    if avail_dec < qty_dec:
        return jsonify({"error": "Consumption qty exceeds available lot quantity"}), 422

    remaining = avail_dec - qty_dec
    lot.quantity = remaining
    if remaining == Decimal("0"):
        lot.status = "consumed"

    link = GenealogyLinkModel(
        link_type="CONSUMPTION",
        parent_lot_id=norm_lot_id,
        po_id=po_id,
        operation_seq=operation_seq,
        qty=qty_dec,
    )
    db.session.add(link)
    db.session.commit()
    return jsonify({"link_id": link.link_id}), 201