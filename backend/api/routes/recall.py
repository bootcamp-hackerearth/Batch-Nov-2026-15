
from collections import deque
from decimal import Decimal

from flask import Blueprint, jsonify, request

from api.models.lot import Lot
from api.models.genealogy_link import GenealogyLink
from api.models.serial import Serial
from api.models.shipment_line import ShipmentLine
from api.models.shipment import Shipment


recall_bp = Blueprint("recall", __name__, url_prefix="/api/v1")


@recall_bp.route("/recall-scope", methods=["GET"])
def recall_scope():
    lot_number = request.args.get("lot_number", "").strip()

    if not lot_number:
        return jsonify({"error": "lot_number is required"}), 400

    matching_lots = Lot.query.filter_by(
        lot_number=lot_number
    ).all()

    if not matching_lots:
        return jsonify({"error": "Lot not found"}), 404

    if len(matching_lots) > 1:
        return jsonify({
            "error": "Multiple lots have this lot number"
        }), 409

    starting_lot = matching_lots[0]

    visited_lots = {starting_lot.lot_id}
    queue = deque([starting_lot.lot_id])

    production_order_ids = set()
    serial_numbers = set()

    while queue:
        current_lot_id = queue.popleft()

        links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id
        ).all()

        for link in links:

            if link.child_lot_id:
                if link.child_lot_id not in visited_lots:
                    visited_lots.add(link.child_lot_id)
                    queue.append(link.child_lot_id)

            if link.link_type == "consume" and link.po_id:
                production_order_ids.add(link.po_id)

            if link.serial_no:
                serial_numbers.add(link.serial_no)

    # Find serials produced by the affected production orders.
    if production_order_ids:
        affected_serials = Serial.query.filter(
            Serial.po_id.in_(production_order_ids)
        ).all()

        for serial in affected_serials:
            serial_numbers.add(serial.serial_no)

    # Find shipment lines linked to affected lots or serials.
    shipment_query = ShipmentLine.query

    conditions = []

    if visited_lots:
        conditions.append(
            ShipmentLine.lot_id.in_(visited_lots)
        )

    if serial_numbers:
        conditions.append(
            ShipmentLine.serial_no.in_(serial_numbers)
        )

    shipment_lines = []

    if conditions:
        from sqlalchemy import or_

        shipment_lines = shipment_query.filter(
            or_(*conditions)
        ).all()

    shipment_ids = {
        line.ship_id for line in shipment_lines
    }

    shipments = Shipment.query.filter(
        Shipment.ship_id.in_(shipment_ids)
    ).all() if shipment_ids else []

    customer_ids = {
        shipment.customer_id for shipment in shipments
    }

    # Calculate stock quantity across all reached lots
    # that are currently available.
    available_lots = Lot.query.filter(
        Lot.lot_id.in_(visited_lots),
        Lot.status == "available"
    ).all()

    in_stock_qty = sum(
        (Decimal(str(lot.quantity)) for lot in available_lots),
        Decimal("0")
    )

    return jsonify({
        "serials": sorted(serial_numbers),
        "shipments": sorted(shipment_ids),
        "customers": sorted(customer_ids),
        "in_stock_qty": float(in_stock_qty)
    }), 200
