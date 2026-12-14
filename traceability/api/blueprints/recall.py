from decimal import Decimal
from flask import Blueprint, jsonify
from sqlalchemy import select
from traceability.db.database import SessionLocal
from traceability.db.models import (
    GenealogyLink,
    Lot,
    ProductionOrder,
    Serial,
    Shipment,
    ShipmentLine,
)

recall_bp = Blueprint("recall", __name__, url_prefix="/api/v1/recall-scope")


@recall_bp.get("/<string:lot_id>")
def get_recall_scope(lot_id: str):
    root_id = lot_id.strip()
    with SessionLocal() as session:
        root_lot = session.get(Lot, root_id)
        if not root_lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        visited_lots: set[str] = set()
        visited_pos: set[str] = set()
        visited_serials: set[str] = set()
        visited_shipments: set[str] = set()

        impacted_lots_map: dict[str, Lot] = {}
        impacted_pos_map: dict[str, dict] = {}
        impacted_serials_map: dict[str, dict] = {}
        impacted_shipments_map: dict[str, dict] = {}

        def _record_shipment_line(line: ShipmentLine) -> None:
            ship = session.get(Shipment, line.ship_id)
            if not ship:
                return
            if ship.ship_id not in visited_shipments:
                visited_shipments.add(ship.ship_id)
                ship_dict = ship.to_dict()
                ship_dict["impacted_lines"] = []
                impacted_shipments_map[ship.ship_id] = ship_dict

            existing_line_ids = {
                ln["line_id"] for ln in impacted_shipments_map[ship.ship_id]["impacted_lines"]
            }
            if line.line_id not in existing_line_ids:
                impacted_shipments_map[ship.ship_id]["impacted_lines"].append(line.to_dict())

        def _walk_serial(serial_no: str) -> None:
            if not serial_no or serial_no in visited_serials:
                return
            visited_serials.add(serial_no)
            serial = session.get(Serial, serial_no)
            if serial:
                impacted_serials_map[serial.serial_no] = serial.to_dict()

            ship_lines = session.scalars(
                select(ShipmentLine).where(ShipmentLine.serial_no == serial_no)
            ).all()
            for sl in ship_lines:
                _record_shipment_line(sl)

        def _walk_po(po_id: str) -> None:
            if not po_id or po_id in visited_pos:
                return
            visited_pos.add(po_id)
            po = session.get(ProductionOrder, po_id)
            if po:
                impacted_pos_map[po.po_id] = po.to_dict()

            for s in session.scalars(select(Serial).where(Serial.po_id == po_id)).all():
                _walk_serial(s.serial_no)

            for lk in session.scalars(select(GenealogyLink).where(GenealogyLink.po_id == po_id)).all():
                if lk.child_lot_id:
                    _walk_lot(lk.child_lot_id)
                if lk.serial_no:
                    _walk_serial(lk.serial_no)

        def _walk_lot(current_lot_id: str) -> None:
            if not current_lot_id or current_lot_id in visited_lots:
                return
            visited_lots.add(current_lot_id)

            lot_obj = session.get(Lot, current_lot_id)
            if lot_obj:
                impacted_lots_map[lot_obj.lot_id] = lot_obj

            # Traverse all outgoing genealogy edges (R-05 unpruned)
            outgoing = session.scalars(
                select(GenealogyLink).where(GenealogyLink.parent_lot_id == current_lot_id)
            ).all()
            for link in outgoing:
                if link.child_lot_id:
                    _walk_lot(link.child_lot_id)
                if link.po_id:
                    _walk_po(link.po_id)
                if link.serial_no:
                    _walk_serial(link.serial_no)

            # Traverse serials directly tied to this lot
            for s in session.scalars(select(Serial).where(Serial.lot_id == current_lot_id)).all():
                _walk_serial(s.serial_no)

            # Traverse shipments directly referencing this lot (R-06 isolated)
            for sl in session.scalars(select(ShipmentLine).where(ShipmentLine.lot_id == current_lot_id)).all():
                _record_shipment_line(sl)

        _walk_lot(root_lot.lot_id)

        impacted_lots = [lt.to_dict() for lt in impacted_lots_map.values()]
        remaining_stock_qty = sum(
            (lt.quantity for lt in impacted_lots_map.values() if lt.status not in ("consumed", "depleted")),
            Decimal("0.000"),
        )
        impacted_shipments = list(impacted_shipments_map.values())
        impacted_customers = sorted({sh["customer_id"] for sh in impacted_shipments})

        return jsonify({
            "source_lot": root_lot.to_dict(),
            "impacted_lots": impacted_lots,
            "remaining_stock_qty": float(remaining_stock_qty),
            "impacted_production_orders": list(impacted_pos_map.values()),
            "impacted_serials": list(impacted_serials_map.values()),
            "impacted_shipments": impacted_shipments,
            "impacted_customers": impacted_customers,
        }), 200
