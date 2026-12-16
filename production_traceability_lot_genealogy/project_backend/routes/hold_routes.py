
from flask import Blueprint, request, jsonify

from services.hold_service import (
    place_lot_on_hold,
    release_lot_hold,
    get_lot_hold_history,
    get_hold_by_id
)

hold_bp = Blueprint(
    "holds",
    __name__,
    url_prefix="/api/holds"
)


def hold_to_dict(hold):
    return {
        "hold_id": hold.hold_id,
        "lot_id": hold.lot_id,
        "hold_reason": hold.hold_reason,
        "inspection_reference": hold.inspection_reference,
        "held_at": hold.held_at.isoformat(),
        "released_at": (
            hold.released_at.isoformat()
            if hold.released_at else None
        ),
        "quality_approval_reference": (
            hold.quality_approval_reference
        ),
        "release_reason": hold.release_reason
    }


@hold_bp.route("/lots/<string:lot_id>", methods=["POST"])
def place_hold_route(lot_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        hold = place_lot_on_hold(
            lot_id=lot_id,
            hold_reason=data.get("hold_reason"),
            inspection_reference=data.get("inspection_reference")
        )

        return jsonify({
            "message": "Lot placed on hold successfully",
            "hold": hold_to_dict(hold)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400



@hold_bp.route("/<string:hold_id>/release", methods=["POST"])
def release_hold_route(hold_id):
    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object is required"}), 400

    # TDD Section 14: Missing quality approval reference -> 422
    approval_reference = data.get("quality_approval_reference")

    if (
        not isinstance(approval_reference, str)
        or not approval_reference.strip()
    ):
        return jsonify({
            "error": "Quality approval reference is required"
        }), 422

    try:
        hold = release_lot_hold(
            hold_id=hold_id,
            quality_approval_reference=approval_reference,
            release_reason=data.get("release_reason")
        )

        return jsonify({
            "message": "Lot hold released successfully",
            "hold": hold_to_dict(hold)
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@hold_bp.route("/lots/<string:lot_id>", methods=["GET"])
def get_lot_hold_history_route(lot_id):
    try:
        holds = get_lot_hold_history(lot_id)

        return jsonify([
            hold_to_dict(hold)
            for hold in holds
        ]), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@hold_bp.route("/<string:hold_id>", methods=["GET"])
def get_hold_route(hold_id):
    try:
        hold = get_hold_by_id(hold_id)

        return jsonify(hold_to_dict(hold)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404
