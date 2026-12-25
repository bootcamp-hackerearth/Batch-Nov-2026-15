
from collections import deque

from flask import Blueprint, jsonify, request

from api import db
from api.models.genealogy_link import GenealogyLink
from api.models.lot import Lot
from api.models.production_order import ProductionOrder
from api.models.serial import Serial
from api.models.shipment import Shipment
from api.models.shipment_line import ShipmentLine


trace_bp = Blueprint("trace", __name__, url_prefix="/api/v1/trace")


@trace_bp.route("/backward", methods=["GET"])
def backward_trace():
    serial_no = request.args.get("serial")
    lot_id = request.args.get("lot")

    if bool(serial_no) == bool(lot_id):
        return jsonify({"error": "Provide exactly one of serial or lot"}), 400

    if serial_no:
        serial = db.session.get(Serial, serial_no)
        if serial is None:
            return jsonify({"error": "Serial not found"}), 404

        start_po_id = serial.po_id
        start_lot_id = None
    else:
        lot = db.session.get(Lot, lot_id)
        if lot is None:
            return jsonify({"error": "Lot not found"}), 404

        start_po_id = None
        start_lot_id = lot.lot_id

    lots = set()
    production_orders = set()
    visited_lots = set()

    queue = deque()

    if start_lot_id:
        queue.append(start_lot_id)

    if start_po_id:
        production_orders.add(start_po_id)
        consumed_links = GenealogyLink.query.filter_by(
            po_id=start_po_id,
            link_type="consume"
        ).all()

        for link in consumed_links:
            if link.parent_lot_id:
                queue.append(link.parent_lot_id)

    while queue:
        current_lot_id = queue.popleft()

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)
        lot = db.session.get(Lot, current_lot_id)

        if lot is None:
            continue

        lots.add(current_lot_id)

        split_links = GenealogyLink.query.filter_by(
            child_lot_id=current_lot_id
        ).all()

        for link in split_links:
            if link.parent_lot_id:
                queue.append(link.parent_lot_id)

        consume_links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id,
            link_type="consume"
        ).all()

        for link in consume_links:
            if link.po_id:
                production_orders.add(link.po_id)

    return jsonify({
        "lots": sorted(lots),
        "production_orders": sorted(production_orders),
        "depth": len(visited_lots)
    }), 200


@trace_bp.route("/forward", methods=["GET"])
def forward_trace():
    start_lot_id = request.args.get("lot")

    if not start_lot_id:
        return jsonify({"error": "Provide a lot ID"}), 400

    start_lot = db.session.get(Lot, start_lot_id)

    if start_lot is None:
        return jsonify({"error": "Lot not found"}), 404

    production_orders = set()
    serials = set()
    shipments = set()
    customers = set()

    visited_lots = set()
    queue = deque([start_lot_id])

    while queue:
        current_lot_id = queue.popleft()

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)

        child_links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id
        ).all()

        for link in child_links:
            if link.child_lot_id:
                queue.append(link.child_lot_id)

            if link.po_id:
                production_orders.add(link.po_id)

        consume_links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id,
            link_type="consume"
        ).all()

        for link in consume_links:
            if link.po_id:
                production_orders.add(link.po_id)

    for po_id in production_orders:
        po_serials = Serial.query.filter_by(po_id=po_id).all()

        for serial in po_serials:
            serials.add(serial.serial_no)

    shipment_lines = ShipmentLine.query.filter(
        db.or_(
            ShipmentLine.serial_no.in_(serials) if serials else False,
            ShipmentLine.lot_id.in_(visited_lots)
        )
    ).all()

    for line in shipment_lines:
        shipment = db.session.get(Shipment, line.ship_id)

        if shipment:
            shipments.add(shipment.ship_id)
            customers.add(shipment.customer_id)

    return jsonify({
        "production_orders": sorted(production_orders),
        "serials": sorted(serials),
        "shipments": sorted(shipments),
        "customers": sorted(customers)
    }), 200
