from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from db.models import HoldModel, LotModel, db
from traceability.ids import is_non_empty_text, is_valid_uuid, normalize_uuid

holds_bp = Blueprint("holds", __name__, url_prefix="/api/v1/holds")


@holds_bp.route("", methods=["GET"])
def list_holds():
    active_only = request.args.get("active", "").lower() == "true"
    query = HoldModel.query
    if active_only:
        query = query.filter(HoldModel.released_at.is_(None))
    holds = query.order_by(HoldModel.placed_at.asc(), HoldModel.hold_id.asc()).all()
    return jsonify({"count": len(holds), "holds": [h.to_dict() for h in holds]}), 200


@holds_bp.route("", methods=["POST"])
def place_hold():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    lot_id = data.get("lot_id")
    reason = data.get("reason")
    if lot_id is None or (isinstance(lot_id, str) and not lot_id.strip()) or not is_non_empty_text(reason, 255):
        return jsonify({"error": "Fields 'lot_id' and 'reason' are required"}), 422
    if not is_valid_uuid(lot_id):
        return jsonify({"error": f"Invalid UUID for lot_id: {lot_id}"}), 400
    norm_lot_id = normalize_uuid(lot_id, "lot_id")

    lot = db.session.get(LotModel, norm_lot_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404
    if lot.status == "consumed":
        return jsonify({"error": "Cannot place a consumed lot on hold"}), 409

    hold = HoldModel(lot_id=norm_lot_id, reason=reason.strip())
    lot.status = "hold"
    db.session.add(hold)
    db.session.commit()
    return jsonify(hold.to_dict()), 201


@holds_bp.route("/<string:hold_id>/release", methods=["PATCH"])
def release_hold(hold_id: str):
    if not is_valid_uuid(hold_id):
        return jsonify({"error": f"Invalid UUID for hold_id: {hold_id}"}), 400
    norm_hold_id = normalize_uuid(hold_id, "hold_id")

    hold = db.session.get(HoldModel, norm_hold_id)
    if not hold:
        return jsonify({"error": f"Hold {norm_hold_id} not found"}), 404
    if hold.released_at is not None:
        return jsonify({"error": "Hold is already released"}), 409

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    released_by = data.get("released_by")
    if not is_non_empty_text(released_by, 100):
        return jsonify({"error": "Field 'released_by' is required"}), 422

    hold.released_at = datetime.now(timezone.utc)
    hold.released_by = released_by.strip()

    lot = db.session.get(LotModel, hold.lot_id)
    active_remaining = HoldModel.query.filter(
        HoldModel.lot_id == hold.lot_id,
        HoldModel.hold_id != hold.hold_id,
        HoldModel.released_at.is_(None),
    ).count()
    if lot and active_remaining == 0 and lot.status == "hold":
        lot.status = "released"

    db.session.commit()
    return jsonify(hold.to_dict()), 200