
from flask import Blueprint, request, jsonify

from services.production_service import (
    create_order,
    get_all_orders,
    get_order_by_id,
    get_consumptions,
    record_consumption
)


production_bp = Blueprint(
    "production",
    __name__,
    url_prefix="/api/production"
)


def order_to_dict(order):
    return {
        "po_id": order.po_id,
        "item_id": order.item_id,
        "qty_planned": str(order.qty_planned),
        "qty_good": str(order.qty_good),
        "started_at": (
            order.started_at.isoformat()
            if order.started_at else None
        ),
        "finished_at": (
            order.finished_at.isoformat()
            if order.finished_at else None
        )
    }


def consumption_to_dict(link):
    return {
        "link_id": link.link_id,
        "link_type": link.link_type,
        "po_id": link.po_id,
        "lot_id": link.parent_lot_id,
        "operation_seq": link.operation_seq,
        "quantity": str(link.qty),
        "created_at": link.created_at.isoformat()
    }


@production_bp.route("/orders", methods=["POST"])
def create_production_order():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        order = create_order(data)

        return jsonify({
            "message": "Production order created successfully",
            "order": order_to_dict(order)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@production_bp.route("/orders", methods=["GET"])
def list_production_orders():
    orders = get_all_orders()

    return jsonify([
        order_to_dict(order)
        for order in orders
    ]), 200


@production_bp.route("/orders/<string:po_id>", methods=["GET"])
def get_production_order(po_id):
    try:
        order = get_order_by_id(po_id)

        return jsonify(order_to_dict(order)), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@production_bp.route(
    "/orders/<string:po_id>/consumptions",
    methods=["GET"]
)
def view_consumptions(po_id):
    try:
        links = get_consumptions(po_id)

        return jsonify([
            consumption_to_dict(link)
            for link in links
        ]), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@production_bp.route(
    "/orders/<string:po_id>/consumptions",
    methods=["POST"]
)
def add_consumption(po_id):
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object is required"}), 400

        link = record_consumption(
            po_id=po_id,
            lot_id=data.get("lot_id"),
            quantity=data.get("quantity"),
            operation_seq=data.get("operation_seq")
        )

        return jsonify({
            "message": "Material consumption recorded successfully",
            "consumption": consumption_to_dict(link)
        }), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
