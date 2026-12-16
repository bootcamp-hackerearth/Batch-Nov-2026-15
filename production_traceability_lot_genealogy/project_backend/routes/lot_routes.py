
from flask import Blueprint, request, jsonify

from services.lot_service import (
    add_lot,
    get_all_lots,
    get_lot_by_id,
    search_lots,
    split_lot,
    merge_lots
)

lot_bp = Blueprint("lots", __name__, url_prefix="/api/lots")


def lot_to_dict(lot):
    return {
        "lot_id": lot.lot_id,
        "item_id": lot.item_id,
        "lot_number": lot.lot_number,
        "quantity": str(lot.quantity),
        "unit": lot.unit,
        "status": lot.status,
        "supplier_id": lot.supplier_id,
        "supplier_lot_no": lot.supplier_lot_no,
        "received_at": lot.received_at.isoformat()
    }


@lot_bp.route("", methods=["POST"])
def create_lot():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        lot = add_lot(data)

        return jsonify({
            "message": "Lot created successfully",
            "lot": lot_to_dict(lot)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@lot_bp.route("", methods=["GET"])
def list_lots():
    lots = get_all_lots()

    return jsonify([
        lot_to_dict(lot) for lot in lots
    ]), 200


@lot_bp.route("/<string:lot_id>", methods=["GET"])
def get_lot(lot_id):
    try:
        lot = get_lot_by_id(lot_id)
        return jsonify(lot_to_dict(lot)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@lot_bp.route("/search", methods=["GET"])
def search_lot():
    try:
        search_term = request.args.get("q", "")
        lots = search_lots(search_term)

        return jsonify([
            lot_to_dict(lot) for lot in lots
        ]), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@lot_bp.route("/<string:lot_id>/split", methods=["POST"])
def split_lot_route(lot_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        child_lots = data.get("child_lots")
        reason = data.get("reason")

        new_lots = split_lot(lot_id, child_lots, reason)

        return jsonify({
            "message": "Lot split successfully",
            "child_lots": [
                lot_to_dict(lot) for lot in new_lots
            ]
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@lot_bp.route("/merge", methods=["POST"])
def merge_lot_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        merged_lot = merge_lots(
            data.get("lot_ids"),
            data.get("new_lot_number"),
            data.get("reason")
        )

        return jsonify({
            "message": "Lots merged successfully",
            "merged_lot": lot_to_dict(merged_lot)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
