from datetime import datetime, timezone
from decimal import Decimal
import math

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from db.models import GenealogyLinkModel, HoldModel, LotModel, db
from traceability.ids import is_non_empty_text, is_valid_uuid, normalize_uuid

lots_bp = Blueprint("lots", __name__, url_prefix="/api/v1/lots")

ALLOWED_STATUSES = {"available", "hold", "released", "consumed"}


def _is_valid_number(value: object, allow_zero: bool = False) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if not math.isfinite(value):
        return False
    return value >= 0 if allow_zero else value > 0


@lots_bp.route("", methods=["GET"])
def list_lots():
    status = request.args.get("status")
    query = LotModel.query
    if status:
        query = query.filter_by(status=status)

    lots = query.order_by(LotModel.received_at.asc(), LotModel.lot_id.asc()).all()
    return jsonify({"count": len(lots), "lots": [lot.to_dict() for lot in lots]}), 200


@lots_bp.route("/<string:lot_id>", methods=["GET"])
def get_lot(lot_id: str):
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_id = normalize_uuid(lot_id, "lot_id")

    lot = db.session.get(LotModel, norm_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_id} not found"}), 404
    return jsonify(lot.to_dict()), 200


@lots_bp.route("", methods=["POST"])
def create_lot():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    required = ("item_id", "lot_number", "quantity", "unit")
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 422

    item_id = data["item_id"]
    lot_number = data["lot_number"]
    unit = data["unit"]
    supplier_id = data.get("supplier_id")
    supplier_lot_no = data.get("supplier_lot_no")

    if not is_non_empty_text(item_id, 64):
        return jsonify({"error": "Field 'item_id' must be a non-empty string (max 64 chars)"}), 422
    if not is_non_empty_text(lot_number, 64):
        return jsonify({"error": "Field 'lot_number' must be a non-empty string (max 64 chars)"}), 422
    if not is_non_empty_text(unit, 16):
        return jsonify({"error": "Field 'unit' must be a non-empty string (max 16 chars)"}), 422
    if supplier_id is not None and not is_non_empty_text(supplier_id, 64):
        return jsonify({"error": "Field 'supplier_id' must be null or a non-empty string (max 64 chars)"}), 422
    if supplier_lot_no is not None and not is_non_empty_text(supplier_lot_no, 64):
        return jsonify({"error": "Field 'supplier_lot_no' must be null or a non-empty string (max 64 chars)"}), 422

    status = data.get("status", "available")
    if status not in ALLOWED_STATUSES:
        return jsonify({"error": f"Invalid status '{status}'"}), 422

    if not _is_valid_number(data["quantity"], allow_zero=True):
        return jsonify({"error": "Field 'quantity' must be a number >= 0 (R-01)"}), 422

    norm_item = item_id.strip()
    norm_lot_no = lot_number.strip()
    norm_supplier = supplier_id.strip() if supplier_id is not None else None
    norm_supplier_lot = supplier_lot_no.strip() if supplier_lot_no is not None else None

    if norm_supplier is None:
        existing_null_sup = LotModel.query.filter(
            LotModel.item_id == norm_item,
            LotModel.supplier_id.is_(None),
            LotModel.lot_number == norm_lot_no,
        ).first()
        if existing_null_sup:
            return jsonify({
                "error": "Duplicate lot_number for this item_id and supplier_id (R-03)"
            }), 409

    lot = LotModel(
        item_id=norm_item,
        lot_number=norm_lot_no,
        quantity=Decimal(str(data["quantity"])),
        unit=unit.strip(),
        status=status,
        supplier_id=norm_supplier,
        supplier_lot_no=norm_supplier_lot,
    )

    try:
        db.session.add(lot)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Duplicate lot_number for this item_id and supplier_id (R-03)"
        }), 409

    return jsonify(lot.to_dict()), 201


@lots_bp.route("/<string:lot_id>", methods=["PATCH"])
def update_lot_status(lot_id: str):
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_id = normalize_uuid(lot_id, "lot_id")

    lot = db.session.get(LotModel, norm_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    if "status" in data:
        new_status = data["status"]
        if new_status not in ALLOWED_STATUSES:
            return jsonify({"error": f"Invalid status '{new_status}'"}), 422
        if lot.status == "consumed" and new_status == "hold":
            return jsonify({"error": "Cannot place a consumed lot on hold"}), 409
        lot.status = new_status

    if "quantity" in data:
        qty = data["quantity"]
        if not _is_valid_number(qty, allow_zero=True):
            return jsonify({"error": "Field 'quantity' must be a number >= 0 (R-01)"}), 422
        lot.quantity = Decimal(str(qty))

    db.session.commit()
    return jsonify(lot.to_dict()), 200


@lots_bp.route("/<string:lot_id>/split", methods=["POST"])
def split_lot_route(lot_id: str):
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_id = normalize_uuid(lot_id, "lot_id")

    parent = db.session.get(LotModel, norm_id)
    if not parent:
        return jsonify({"error": f"Lot {norm_id} not found"}), 404
    if parent.status == "hold":
        return jsonify({"error": "Cannot split a lot that is on hold"}), 409
    if parent.status == "consumed":
        return jsonify({"error": "Cannot split a consumed lot"}), 409

    data = request.get_json(silent=True) or {}
    parts = data.get("parts")
    if not isinstance(parts, list) or len(parts) < 2:
        return jsonify({"error": "Field 'parts' must be a list of at least 2 quantities"}), 422

    quantities = []
    for part in parts:
        qty = part.get("quantity") if isinstance(part, dict) else None
        if not _is_valid_number(qty, allow_zero=False):
            return jsonify({"error": "Each part requires a positive 'quantity'"}), 422
        quantities.append(Decimal(str(qty)))

    if sum(quantities) != Decimal(str(parent.quantity)):
        return jsonify({"error": "Sum of split parts must equal parent lot quantity"}), 422

    child_lot_ids = []
    try:
        for idx, qty in enumerate(quantities, start=1):
            child = LotModel(
                item_id=parent.item_id,
                lot_number=f"{parent.lot_number}-S{idx}",
                quantity=qty,
                unit=parent.unit,
                status="available",
                supplier_id=parent.supplier_id,
                supplier_lot_no=parent.supplier_lot_no,
            )
            db.session.add(child)
            db.session.flush()
            child_lot_ids.append(child.lot_id)

            db.session.add(
                GenealogyLinkModel(
                    link_type="SPLIT",
                    parent_lot_id=parent.lot_id,
                    child_lot_id=child.lot_id,
                    qty=qty,
                )
            )

        parent.quantity = Decimal("0")
        parent.status = "consumed"
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Split child lot_number collides with an existing lot (R-03)"}), 409

    return jsonify({"child_lot_ids": child_lot_ids}), 201


@lots_bp.route("/<string:lot_id>/hold", methods=["POST"])
def hold_lot_route(lot_id: str):
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_id = normalize_uuid(lot_id, "lot_id")

    lot = db.session.get(LotModel, norm_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_id} not found"}), 404
    if lot.status == "consumed":
        return jsonify({"error": "Cannot place a consumed lot on hold"}), 409

    data = request.get_json(silent=True) or {}
    reason = data.get("reason")
    if not is_non_empty_text(reason, 255):
        return jsonify({"error": "Field 'reason' is required"}), 422

    hold = HoldModel(lot_id=norm_id, reason=reason.strip())
    lot.status = "hold"
    db.session.add(hold)
    db.session.commit()
    return jsonify({"lot_id": lot.lot_id, "hold_id": hold.hold_id, "status": lot.status}), 200


@lots_bp.route("/<string:lot_id>/release", methods=["POST"])
def release_lot_route(lot_id: str):
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_id = normalize_uuid(lot_id, "lot_id")

    lot = db.session.get(LotModel, norm_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_id} not found"}), 404
    if lot.status != "hold":
        return jsonify({"error": "Lot is not currently on hold"}), 409

    data = request.get_json(silent=True) or {}
    approval_ref = data.get("quality_approval_ref")
    if not is_non_empty_text(approval_ref, 100):
        return jsonify({"error": "Field 'quality_approval_ref' is required"}), 422

    now = datetime.now(timezone.utc)
    active_holds = HoldModel.query.filter(
        HoldModel.lot_id == norm_id,
        HoldModel.released_at.is_(None),
    ).all()
    for hold in active_holds:
        hold.released_at = now
        hold.released_by = approval_ref.strip()

    lot.status = "released"
    db.session.commit()
    return jsonify({"lot_id": lot.lot_id, "status": lot.status}), 200