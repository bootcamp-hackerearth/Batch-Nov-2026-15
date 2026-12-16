from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from db.models import ProductionOrderModel, db
from db.models import GenealogyLinkModel, LotModel, ProductionOrderModel, db

po_bp = Blueprint("production_orders", __name__, url_prefix="/api/v1/production-orders")


@po_bp.route("", methods=["GET"])
def list_production_orders():
    orders = ProductionOrderModel.query.order_by(ProductionOrderModel.po_id.asc()).all()
    return jsonify({
        "count": len(orders),
        "production_orders": [po.to_dict() for po in orders],
    }), 200


@po_bp.route("/<int:po_id>", methods=["GET"])
def get_production_order(po_id: int):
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

    qty_planned = data["qty_planned"]
    if isinstance(qty_planned, bool) or not isinstance(qty_planned, (int, float)) or qty_planned <= 0:
        return jsonify({"error": "Field 'qty_planned' must be a number > 0"}), 422

    qty_good = data.get("qty_good", 0)
    if isinstance(qty_good, bool) or not isinstance(qty_good, (int, float)) or qty_good < 0:
        return jsonify({"error": "Field 'qty_good' must be a number >= 0"}), 422

    po = ProductionOrderModel(
        item_id=data["item_id"],
        qty_planned=qty_planned,
        qty_good=qty_good,
    )
    db.session.add(po)
    db.session.commit()
    return jsonify(po.to_dict()), 201


@po_bp.route("/<int:po_id>", methods=["PATCH"])
def update_production_order(po_id: int):
    po = db.session.get(ProductionOrderModel, po_id)
    if not po:
        return jsonify({"error": f"Production order {po_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    if "qty_good" in data:
        qty_good = data["qty_good"]
        if isinstance(qty_good, bool) or not isinstance(qty_good, (int, float)) or qty_good < 0:
            return jsonify({"error": "Field 'qty_good' must be a number >= 0"}), 422
        po.qty_good = qty_good

    if data.get("mark_finished") is True and po.finished_at is None:
        po.finished_at = datetime.now(timezone.utc)

    db.session.commit()
    return jsonify(po.to_dict()), 200

@po_bp.route("/<int:po_id>/consume", methods=["POST"])
def consume_lot_for_po(po_id: int):
    po = db.session.get(ProductionOrderModel, po_id)
    if not po:
        return jsonify({"error": f"Production order {po_id} not found"}), 404

    data = request.get_json(silent=True) or {}
    lot_id = data.get("lot_id")
    operation_seq = data.get("operation_seq")
    qty = data.get("qty")

    if not lot_id or isinstance(qty, bool) or not isinstance(qty, (int, float)) or qty <= 0:
        return jsonify({"error": "Fields 'lot_id' and positive 'qty' are required"}), 422

    lot = db.session.get(LotModel, lot_id)
    if not lot:
        return jsonify({"error": f"Lot {lot_id} not found"}), 404
    if lot.status == "hold":
        return jsonify({"error": f"Lot {lot_id} is on hold and cannot be consumed"}), 409
    if float(lot.quantity) < float(qty):
        return jsonify({"error": "Consumption qty exceeds available lot quantity"}), 422

    lot.quantity = float(lot.quantity) - float(qty)
    if lot.quantity <= 0:
        lot.quantity = 0
        lot.status = "consumed"

    link = GenealogyLinkModel(
        link_type="CONSUMPTION",
        parent_lot_id=lot_id,
        po_id=po_id,
        operation_seq=operation_seq,
        qty=qty,
    )
    db.session.add(link)
    db.session.commit()
    return jsonify({"link_id": link.link_id}), 201