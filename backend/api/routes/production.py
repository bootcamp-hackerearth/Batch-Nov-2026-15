
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request

from api import db
from api.models.lot import Lot
from api.models.production_order import ProductionOrder
from api.models.genealogy_link import GenealogyLink


production_bp = Blueprint(
    "production",
    __name__,
    url_prefix="/api/v1/production-orders"
)


@production_bp.route("", methods=["POST"])
def create_production_order():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 422

    po_id = data.get("po_id")
    item_id = data.get("item_id")
    lot_id = data.get("lot_id")
    raw_quantity = data.get("qty_planned")

    if not po_id or not item_id or not lot_id or raw_quantity is None:
        return jsonify({
            "error": "po_id, item_id, lot_id and qty_planned are required"
        }), 422

    po_id = str(po_id).strip()
    item_id = str(item_id).strip()
    lot_id = str(lot_id).strip()

    if not po_id or not item_id or not lot_id:
        return jsonify({
            "error": "po_id, item_id and lot_id cannot be blank"
        }), 422

    # Validate the linked Lot.
    lot = db.session.get(Lot, lot_id)

    if lot is None:
        return jsonify({"error": "Lot not found"}), 404

    if lot.status != "available":
        return jsonify({
            "error": "Only available lots can be assigned to a Production Order"
        }), 409

    if Decimal(str(lot.quantity)) <= 0:
        return jsonify({
            "error": "Lot has no available quantity"
        }), 409

    # Validate planned quantity.
    try:
        quantity = Decimal(str(raw_quantity))
    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "error": "qty_planned must be a valid number"
        }), 422

    if not quantity.is_finite() or quantity <= 0:
        return jsonify({
            "error": "qty_planned must be greater than zero"
        }), 422

    if quantity.as_tuple().exponent < -3:
        return jsonify({
            "error": "qty_planned supports at most 3 decimal places"
        }), 422

    # Check duplicate Production Order ID.
    existing_order = db.session.get(ProductionOrder, po_id)

    if existing_order:
        return jsonify({
            "error": "Production Order ID already exists"
        }), 409

    production_order = ProductionOrder(
        po_id=po_id,
        item_id=item_id,
        lot_id=lot_id,
        qty_planned=quantity,
        qty_good=Decimal("0")
    )

    try:
        db.session.add(production_order)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "po_id": production_order.po_id,
        "lot_id": production_order.lot_id
    }), 201


@production_bp.route("/<string:po_id>/consume", methods=["POST"])
def consume_lot(po_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 422

    lot_id = data.get("lot_id")
    operation_seq = data.get("operation_seq")
    raw_quantity = data.get("qty")

    if not lot_id or raw_quantity is None or operation_seq is None:
        return jsonify({
            "error": "lot_id, operation_seq and qty are required"
        }), 422

    lot_id = str(lot_id).strip()

    if not lot_id:
        return jsonify({"error": "lot_id cannot be blank"}), 422

    production_order = db.session.get(ProductionOrder, po_id)

    if production_order is None:
        return jsonify({"error": "Production order not found"}), 404

    # Enforce the Lot linked during Production Order creation.
    if production_order.lot_id is None:
        return jsonify({
            "error": "Production Order has no linked Lot"
        }), 409

    if lot_id != production_order.lot_id:
        return jsonify({
            "error": "This Lot is not linked to the Production Order"
        }), 409

    lot = db.session.get(Lot, lot_id)

    if lot is None:
        return jsonify({"error": "Lot not found"}), 404

    if lot.status == "hold":
        return jsonify({"error": "A lot on hold cannot be consumed"}), 409

    if lot.status == "consumed":
        return jsonify({"error": "Lot has already been consumed"}), 409

    if lot.status != "available":
        return jsonify({"error": "Lot is not available for consumption"}), 409

    try:
        quantity = Decimal(str(raw_quantity))
        operation_seq = int(operation_seq)
    except (InvalidOperation, ValueError, TypeError):
        return jsonify({"error": "Invalid quantity or operation_seq"}), 422

    if not quantity.is_finite() or quantity <= 0:
        return jsonify({"error": "Quantity must be greater than zero"}), 422

    if quantity.as_tuple().exponent < -3:
        return jsonify({
            "error": "Quantity supports at most 3 decimal places"
        }), 422

    if operation_seq < 0:
        return jsonify({"error": "operation_seq cannot be negative"}), 422

    if quantity > Decimal(str(lot.quantity)):
        return jsonify({
            "error": "Consumption quantity exceeds available lot quantity"
        }), 422

    try:
        link = GenealogyLink(
            link_type="consume",
            parent_lot_id=lot.lot_id,
            po_id=production_order.po_id,
            operation_seq=operation_seq,
            qty=quantity
        )

        db.session.add(link)

        lot.quantity = Decimal(str(lot.quantity)) - quantity

        if lot.quantity == 0:
            lot.status = "consumed"

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({"link_id": link.link_id}), 201
