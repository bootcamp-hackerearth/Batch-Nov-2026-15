from collections import deque

from flask import Blueprint, jsonify, request

from db.models import (
    GenealogyLinkModel,
    LotModel,
    SerialModel,
    ShipmentLineModel,
    ShipmentModel,
    db,
)
from traceability.ids import is_valid_uuid, normalize_uuid

trace_bp = Blueprint("trace", __name__, url_prefix="/api/v1")


def _forward_trace_from_lot(start_lot_id: str):
    queue = deque([start_lot_id])
    visited_lots = {start_lot_id}
    po_ids = set()
    serial_nos = set()

    while queue:
        current_lot_id = queue.popleft()
        links = GenealogyLinkModel.query.filter_by(parent_lot_id=current_lot_id).all()
        for link in links:
            if link.child_lot_id and link.child_lot_id not in visited_lots:
                visited_lots.add(link.child_lot_id)
                queue.append(link.child_lot_id)
            if link.po_id:
                po_ids.add(link.po_id)
            if link.serial_no:
                serial_nos.add(link.serial_no)

    if po_ids:
        for s in SerialModel.query.filter(SerialModel.po_id.in_(po_ids)).all():
            serial_nos.add(s.serial_no)

    ship_ids = set()
    if visited_lots:
        for line in ShipmentLineModel.query.filter(ShipmentLineModel.lot_id.in_(visited_lots)).all():
            ship_ids.add(line.ship_id)
    if serial_nos:
        for line in ShipmentLineModel.query.filter(ShipmentLineModel.serial_no.in_(serial_nos)).all():
            ship_ids.add(line.ship_id)

    customers = set()
    if ship_ids:
        for ship in ShipmentModel.query.filter(ShipmentModel.ship_id.in_(ship_ids)).all():
            customers.add(ship.customer_id)

    return visited_lots, sorted(po_ids), sorted(serial_nos), sorted(ship_ids), sorted(customers)


@trace_bp.route("/trace/backward", methods=["GET"])
def trace_backward():
    serial_no = request.args.get("serial")
    lot_param = request.args.get("lot")

    if not serial_no and not lot_param:
        return jsonify({"error": "Provide 'serial' or 'lot' query parameter"}), 400

    queue = deque()
    visited_lots = set()
    po_ids = set()
    max_depth = 0

    if serial_no:
        serial = db.session.get(SerialModel, serial_no.strip())
        if not serial:
            return jsonify({"error": f"Serial {serial_no} not found"}), 404
        po_ids.add(serial.po_id)
        po_links = GenealogyLinkModel.query.filter_by(po_id=serial.po_id).all()
        for link in po_links:
            if link.parent_lot_id and link.parent_lot_id not in visited_lots:
                visited_lots.add(link.parent_lot_id)
                queue.append((link.parent_lot_id, 1))
    else:
        if not is_valid_uuid(lot_param):
            return jsonify({"error": f"Invalid UUID for lot: {lot_param}"}), 400
        norm_lot_id = normalize_uuid(lot_param, "lot")
        lot = db.session.get(LotModel, norm_lot_id)
        if not lot:
            return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404
        visited_lots.add(lot.lot_id)
        queue.append((lot.lot_id, 0))

    while queue:
        current_lot_id, depth = queue.popleft()
        max_depth = max(max_depth, depth)
        links = GenealogyLinkModel.query.filter_by(child_lot_id=current_lot_id).all()
        for link in links:
            if link.po_id:
                po_ids.add(link.po_id)
            if link.parent_lot_id and link.parent_lot_id not in visited_lots:
                visited_lots.add(link.parent_lot_id)
                queue.append((link.parent_lot_id, depth + 1))

    return jsonify({
        "lots": sorted(visited_lots),
        "production_orders": sorted(po_ids),
        "depth": max_depth,
    }), 200


@trace_bp.route("/trace/forward", methods=["GET"])
def trace_forward():
    lot_param = request.args.get("lot")
    if not lot_param:
        return jsonify({"error": "Valid UUID 'lot' query parameter is required"}), 400
    if not is_valid_uuid(lot_param):
        return jsonify({"error": f"Invalid UUID for lot: {lot_param}"}), 400

    norm_lot_id = normalize_uuid(lot_param, "lot")
    lot = db.session.get(LotModel, norm_lot_id)
    if not lot:
        return jsonify({"error": f"Lot {norm_lot_id} not found"}), 404

    _, po_ids, serial_nos, ship_ids, customers = _forward_trace_from_lot(lot.lot_id)
    return jsonify({
        "production_orders": po_ids,
        "serials": serial_nos,
        "shipments": ship_ids,
        "customers": customers,
    }), 200


@trace_bp.route("/recall-scope", methods=["GET"])
def recall_scope():
    lot_number = request.args.get("lot_number")
    if not lot_number:
        return jsonify({"error": "Query parameter 'lot_number' is required"}), 400

    lot = LotModel.query.filter_by(lot_number=lot_number.strip()).first()
    if not lot:
        return jsonify({"error": f"Lot '{lot_number}' not found"}), 404

    visited_lots, _, serial_nos, ship_ids, customers = _forward_trace_from_lot(lot.lot_id)
    in_stock_qty = sum(
        float(l.quantity)
        for l in LotModel.query.filter(
            LotModel.lot_id.in_(visited_lots),
            LotModel.status == "available",
        ).all()
    )

    return jsonify({
        "serials": serial_nos,
        "shipments": ship_ids,
        "customers": customers,
        "in_stock_qty": in_stock_qty,
    }), 200