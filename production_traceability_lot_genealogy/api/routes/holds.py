from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from db.models import HoldModel, LotModel, db

holds_bp = Blueprint("holds", __name__, url_prefix="/api/v1/holds")


@holds_bp.route("", methods=["GET"])
def list_holds():
    active_only = request.args.get("active", "").lower() == "true"
    query = HoldModel.query
    if active_only:
        query = query.filter(HoldModel.released_at.is_(None))
    holds = query.order_by(HoldModel.hold_id.asc()).all()
    return jsonify({"count": len(holds), "holds": [h.to_dict() for h in holds]}), 200


@holds_bp.route("", methods=["POST"])
def place_hold():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    lot_id = data.get("lot_id")
    reason = data.get("reason")
    if not lot_id or not reason:
        return jsonify({"error": "Fields 'lot_id' and 'reason' are required"}), 422

    lot = db.session.get(LotModel, lot_id)
    if not lot:
        return jsonify({"error": f"Lot {lot_id} not found"}), 404

    hold = HoldModel(lot_id=lot_id, reason=reason)
    lot.status = "hold"
    db.session.add(hold)
    db.session.commit()
    return jsonify(hold.to_dict()), 201


@holds_bp.route("/<int:hold_id>/release", methods=["PATCH"])
def release_hold(hold_id: int):
    hold = db.session.get(HoldModel, hold_id)
    if not hold:
        return jsonify({"error": f"Hold {hold_id} not found"}), 404
    if hold.released_at is not None:
        return jsonify({"error": "Hold is already released"}), 409

    data = request.get_json(silent=True) or {}
    released_by = data.get("released_by")
    if not released_by:
        return jsonify({"error": "Field 'released_by' is required"}), 422

    hold.released_at = datetime.now(timezone.utc)
    hold.released_by = released_by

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