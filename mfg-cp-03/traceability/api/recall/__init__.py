
from collections import deque

from flask import Blueprint, jsonify, request
from sqlalchemy import or_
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
from traceability.validation import clean_text


recall_bp = Blueprint("recall", __name__)


@recall_bp.route("/api/v1/recall-scope", methods=["GET"])
def recall_scope_api():
    try:
        lot_number = clean_text(
            request.args.get("lot_number"), "lot_number"
        )

        with SessionLocal() as session:
            # 1. Find every lot matching this lot number.
            matched_lots = (
                session.query(DBLot)
                .filter(DBLot.lot_number == lot_number)
                .all()
            )

            if not matched_lots:
                raise NotFoundError("lot not found")

            # 2. Follow split/merge genealogy to descendant lots.
            visited_lots = set()
            queue = deque(lot.lot_id for lot in matched_lots)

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

            # 3. Calculate remaining stock of the recalled item(s).
            recalled_item_ids = {
                lot.item_id for lot in matched_lots
            }

            in_stock_qty = (
                session.query(DBLot.quantity)
                .filter(
                    DBLot.lot_id.in_(visited_lots),
                    DBLot.item_id.in_(recalled_item_ids),
                    DBLot.status.in_(["available", "released", "hold"]),
                )
                .all()
            )

            total_stock = sum(
                (row[0] for row in in_stock_qty),
                start=0,
            )

            # 4. Find production orders consuming reached lots.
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

            # 5. Find serials produced by those orders.
            serials = set()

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

            # 6. Find shipments containing reached lots or serials.
            conditions = [
                DBShipmentLine.lot_id.in_(visited_lots)
            ]

            if serials:
                conditions.append(
                    DBShipmentLine.serial_no.in_(serials)
                )

            shipment_lines = (
                session.query(DBShipmentLine)
                .filter(or_(*conditions))
                .all()
            )

            shipment_ids = {
                line.ship_id for line in shipment_lines
            }

            shipment_records = []

            if shipment_ids:
                shipment_records = (
                    session.query(DBShipment)
                    .filter(DBShipment.ship_id.in_(shipment_ids))
                    .all()
                )

            shipments = sorted({
                shipment.ship_id
                for shipment in shipment_records
            })

            customers = sorted({
                shipment.customer_id
                for shipment in shipment_records
            })

            return jsonify({
                "serials": sorted(serials),
                "shipments": shipments,
                "customers": customers,
                "in_stock_qty": str(total_stock),
            }), 200

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404

    except SQLAlchemyError:
        return jsonify({
            "error": "DatabaseError",
            "message": "recall scope could not be completed",
            "status": 500,
            "details": {},
        }), 500
