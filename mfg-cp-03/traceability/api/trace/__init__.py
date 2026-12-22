from collections import deque

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from traceability.database.connection import SessionLocal
from traceability.database.models import (
    Lot as DBLot,
    ProductionOrder as DBProductionOrder,
    Serial as DBSerial,
    GenealogyLink as DBGenealogyLink,
    Shipment as DBShipment,
    ShipmentLine as DBShipmentLine,
)
from traceability.errors import ValidationError, NotFoundError


trace_bp = Blueprint(
    "trace",
    __name__,
    url_prefix="/api/v1/trace"
)


@trace_bp.route("/backward", methods=["GET"])
def backward_trace_api():
    serial_no = request.args.get("serial")
    lot_id = request.args.get("lot")

    # Exactly one of serial or lot must be provided.
    if bool(serial_no) == bool(lot_id):
        error = ValidationError(
            "provide exactly one of serial or lot"
        )
        return jsonify(error.to_dict()), 422

    try:
        with SessionLocal() as session:
            lots_found = set()
            production_orders = set()
            visited_lots = set()
            visited_orders = set()
            queue = deque()
            depth = 0
            def process_production_order(po_id, current_depth):

                nonlocal depth
                if po_id in visited_orders:
                    return

                visited_orders.add(po_id)
                production_orders.add(po_id)
                depth = max(depth, current_depth)

                consume_links = (
                    session.query(DBGenealogyLink)
                    .filter(
                        DBGenealogyLink.link_type == "consume",
                        DBGenealogyLink.po_id == po_id,
                    )
                    .all()
                )

                for link in consume_links:
                    if link.parent_lot_id:
                        queue.append((link.parent_lot_id, current_depth + 1))

            # Case 1: Start from a finished-product serial.
            if serial_no:
                serial = session.get(DBSerial, serial_no)

                if serial is None:
                    raise NotFoundError("serial not found")

                process_production_order(serial.po_id, 0)

            # Case 2: Start from a lot.
            else:
                lot = session.get(DBLot, lot_id)

                if lot is None:
                    raise NotFoundError("lot not found")

                queue.append((lot.lot_id, 0))

            # Walk backwards through split/merge genealogy.
            while queue:
                current_lot_id, current_depth = queue.popleft()

                if current_lot_id in visited_lots:
                    continue

                visited_lots.add(current_lot_id)
                lots_found.add(current_lot_id)
                depth = max(depth, current_depth)
                consume_links = session.query(DBGenealogyLink).filter(
                    DBGenealogyLink.link_type == "consume",
                    DBGenealogyLink.parent_lot_id == current_lot_id,
                ).all()

                for link in consume_links:
                    if link.po_id:
                        process_production_order(link.po_id, current_depth + 1)
                parent_links = (
                    session.query(DBGenealogyLink)
                    .filter(
                        DBGenealogyLink.child_lot_id == current_lot_id,
                        DBGenealogyLink.link_type.in_(["split", "merge"]),
                    )
                    .all()
                )

                for link in parent_links:
                    if link.parent_lot_id:
                        queue.append(
                            (link.parent_lot_id, current_depth + 1)
                        )
                # Find the production order that created this finished lot.
                pack_links = (
                    session.query(DBGenealogyLink)
                    .filter(
                        DBGenealogyLink.link_type == "pack",
                        DBGenealogyLink.child_lot_id == current_lot_id,
                    )
                    .all()
                )

                for link in pack_links:
                    if link.po_id:
                        process_production_order(link.po_id, current_depth)
            return jsonify({
                "lots": sorted(lots_found),
                "production_orders": sorted(production_orders),
                "depth": depth,
            }), 200

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except SQLAlchemyError:
        return jsonify({
            "error": "DatabaseError",
            "message": "backward trace could not be completed",
            "status": 500,
            "details": {},
        }), 500



@trace_bp.route("/forward", methods=["GET"])
def forward_trace_api():
    lot_id = request.args.get("lot")

    if not lot_id:
        error = ValidationError("lot is required")
        return jsonify(error.to_dict()), 422

    try:
        with SessionLocal() as session:
            start_lot = session.get(DBLot, lot_id)

            if start_lot is None:
                raise NotFoundError("lot not found")

            visited_lots = set()
            production_orders = set()
            serials = set()
            shipments = set()
            customers = set()

            queue = deque([start_lot.lot_id])

            # STEP 1: Follow split links to all child lots.
            while queue:
                current_lot_id = queue.popleft()

                if current_lot_id in visited_lots:
                    continue

                visited_lots.add(current_lot_id)

                child_links = (
                    session.query(DBGenealogyLink)
                    .filter(
                        DBGenealogyLink.link_type.in_(["split", "merge"]),
                        DBGenealogyLink.parent_lot_id == current_lot_id,
                    )
                    .all()
                )

                for link in child_links:
                    if link.child_lot_id:
                        queue.append(link.child_lot_id)

            # STEP 2: Find production orders consuming reached lots.
            consume_links = (
                session.query(DBGenealogyLink)
                .filter(
                    DBGenealogyLink.link_type == "consume",
                    DBGenealogyLink.parent_lot_id.in_(visited_lots),
                )
                .all()
            )

            production_orders = {
                link.po_id
                for link in consume_links
                if link.po_id
            }

            # STEP 3: Find every serial produced by those orders.
            if production_orders:
                serial_records = (
                    session.query(DBSerial)
                    .filter(DBSerial.po_id.in_(production_orders))
                    .all()
                )

                serials = {
                    serial.serial_no
                    for serial in serial_records
                }

            # STEP 4: Find shipments containing reached lots or serials.
            shipment_query = session.query(DBShipmentLine)

            conditions = []

            if visited_lots:
                conditions.append(
                    DBShipmentLine.lot_id.in_(visited_lots)
                )

            if serials:
                conditions.append(
                    DBShipmentLine.serial_no.in_(serials)
                )

            if conditions:
                from sqlalchemy import or_

                shipment_lines = (
                    shipment_query
                    .filter(or_(*conditions))
                    .all()
                )

                shipment_ids = {
                    line.ship_id for line in shipment_lines
                }

                if shipment_ids:
                    shipment_records = (
                        session.query(DBShipment)
                        .filter(DBShipment.ship_id.in_(shipment_ids))
                        .all()
                    )

                    shipments = {
                        shipment.ship_id
                        for shipment in shipment_records
                    }

                    customers = {
                        shipment.customer_id
                        for shipment in shipment_records
                    }

        return jsonify({
            "production_orders": sorted(production_orders),
            "serials": sorted(serials),
            "shipments": sorted(shipments),
            "customers": sorted(customers),
        }), 200

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except SQLAlchemyError:
        return jsonify({
            "error": "DatabaseError",
            "message": "forward trace could not be completed",
            "status": 500,
            "details": {},
        }), 500
