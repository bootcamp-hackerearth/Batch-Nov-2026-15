from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from db.models import LotModel, db

lots_bp = Blueprint("lots", __name__, url_prefix="/api/v1/lots")

ALLOWED_STATUSES = {"available", "hold", "released", "consumed"}


@lots_bp.route("", methods=["GET"])
def list_lots():
    status = request.args.get("status")
    query = LotModel.query
    if status:
        query = query.filter_by(status=status)

    lots = query.order_by(LotModel.lot_id.asc()).all()
    return jsonify({"count": len(lots), "lots": [lot.to_dict() for lot in lots]}), 200


@lots_bp.route("/<int:lot_id>", methods=["GET"])
def get_lot(lot_id: int):
    lot = db.session.get(LotModel, lot_id)
    if not lot:
        return jsonify({"error": f"Lot {lot_id} not found"}), 404
    return jsonify(lot.to_dict()), 200


@lots_bp.route("", methods=["POST"])
def create_lot():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    required = ("item_id", "lot_number", "quantity", "unit", "supplier_id")
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 422

    status = data.get("status", "available")
    if status not in ALLOWED_STATUSES:
        return jsonify({"error": f"Invalid status '{status}'"}), 422

    if isinstance(data["quantity"], bool) or not isinstance(data["quantity"], (int, float)) or data["quantity"] < 0:
        return jsonify({"error": "Field 'quantity' must be a number >= 0 (R-01)"}), 422

    lot = LotModel(
        item_id=data["item_id"],
        lot_number=str(data["lot_number"]).strip(),
        quantity=data["quantity"],
        unit=str(data["unit"]).strip(),
        status=status,
        supplier_id=data["supplier_id"],
        supplier_lot_no=data.get("supplier_lot_no"),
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


@lots_bp.route("/<int:lot_id>", methods=["PATCH"])
def update_lot_status(lot_id: int):
    lot = db.session.get(LotModel, lot_id)
    if not lot:
        return jsonify({"error": f"Lot {lot_id} not found"}), 404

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
        if isinstance(qty, bool) or not isinstance(qty, (int, float)) or qty < 0:
            return jsonify({"error": "Field 'quantity' must be a number >= 0 (R-01)"}), 422
        lot.quantity = qty

    db.session.commit()
    return jsonify(lot.to_dict()), 200