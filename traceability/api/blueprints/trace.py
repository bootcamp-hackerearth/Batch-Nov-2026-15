from flask import Blueprint, jsonify
from sqlalchemy import or_, select
from traceability.db.database import SessionLocal
from traceability.db.models import (
    GenealogyLink,
    Lot,
    ProductionOrder,
    Serial,
    Shipment,
    ShipmentLine,
)

trace_bp = Blueprint("trace", __name__, url_prefix="/api/v1/trace")


@trace_bp.get("/backward/<string:target_id>")
def trace_backward(target_id: str):
    target_key = target_id.strip()
    with SessionLocal() as session:
        serial = session.get(Serial, target_key.upper())
        lot = None if serial else session.get(Lot, target_key)

        if not serial and not lot:
            return jsonify({
                "error": "Not Found",
                "message": f"Target lot or serial '{target_id}' not found",
            }), 404

        visited_lots: set[str] = set()
        visited_pos: set[str] = set()
        visited_links: set[str] = set()

        upstream_lots: dict[str, dict] = {}
        production_orders: dict[str, dict] = {}
        links_collected: list[dict] = []

        def _record_link(link: GenealogyLink) -> None:
            if link.link_id not in visited_links:
                visited_links.add(link.link_id)
                links_collected.append(link.to_dict())

        def _walk_po_upstream(po_id: str, depth: int) -> None:
            if not po_id or po_id in visited_pos:
                return
            visited_pos.add(po_id)
            po = session.get(ProductionOrder, po_id)
            if po:
                production_orders[po.po_id] = po.to_dict()

            consume_links = session.scalars(
                select(GenealogyLink).where(
                    GenealogyLink.po_id == po_id,
                    GenealogyLink.link_type == "consume",
                )
            ).all()
            for cl in consume_links:
                _record_link(cl)
                if cl.parent_lot_id:
                    _walk_lot_upstream(cl.parent_lot_id, depth + 1)

        def _walk_lot_upstream(current_lot_id: str, depth: int) -> None:
            if not current_lot_id or current_lot_id in visited_lots:
                return
            visited_lots.add(current_lot_id)

            current_lot = session.get(Lot, current_lot_id)
            if current_lot:
                upstream_lots[current_lot.lot_id] = current_lot.to_dict()

            incoming_links = session.scalars(
                select(GenealogyLink).where(GenealogyLink.child_lot_id == current_lot_id)
            ).all()
            for link in incoming_links:
                _record_link(link)
                if link.parent_lot_id:
                    _walk_lot_upstream(link.parent_lot_id, depth + 1)
                if link.po_id:
                    _walk_po_upstream(link.po_id, depth + 1)

        if serial:
            target_type = "serial"
            target_info = serial.to_dict()

            serial_links = session.scalars(
                select(GenealogyLink).where(GenealogyLink.serial_no == serial.serial_no)
            ).all()
            for sl in serial_links:
                _record_link(sl)
                if sl.parent_lot_id:
                    _walk_lot_upstream(sl.parent_lot_id, 1)
                if sl.po_id:
                    _walk_po_upstream(sl.po_id, 1)

            if serial.lot_id:
                _walk_lot_upstream(serial.lot_id, 1)
            if serial.po_id:
                _walk_po_upstream(serial.po_id, 1)
        else:
            target_type = "lot"
            target_info = lot.to_dict()
            _walk_lot_upstream(lot.lot_id, 0)

        # Root raw lots are upstream lots that have no incoming parent_lot_id in our collected graph
        child_ids_in_graph = {
            lk["child_lot_id"] for lk in links_collected if lk.get("child_lot_id")
        }
        root_raw_lots = [
            lot_dict
            for lid, lot_dict in upstream_lots.items()
            if lid not in child_ids_in_graph
        ]

        return jsonify({
            "target_id": target_info.get("serial_no") or target_info.get("lot_id"),
            "target_type": target_type,
            "target": target_info,
            "root_raw_lots": root_raw_lots,
            "upstream_lots": list(upstream_lots.values()),
            "production_orders": list(production_orders.values()),
            "genealogy_links": links_collected,
        }), 200


@trace_bp.get("/forward/<string:lot_id>")
def trace_forward(lot_id: str):
    root_id = lot_id.strip()
    with SessionLocal() as session:
        root_lot = session.get(Lot, root_id)
        if not root_lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        visited_lots: set[str] = set()
        visited_pos: set[str] = set()
        visited_serials: set[str] = set()
        visited_shipments: set[str] = set()
        visited_links: set[str] = set()

        downstream_lots: dict[str, dict] = {}
        production_orders: dict[str, dict] = {}
        serials_map: dict[str, dict] = {}
        shipments_map: dict[str, dict] = {}
        links_collected: list[dict] = []

        def _record_link(link: GenealogyLink) -> None:
            if link.link_id not in visited_links:
                visited_links.add(link.link_id)
                links_collected.append(link.to_dict())

        def _record_shipment_by_id(ship_id: str) -> None:
            if not ship_id or ship_id in visited_shipments:
                return
            visited_shipments.add(ship_id)
            shipment = session.get(Shipment, ship_id)
            if shipment:
                lines = session.scalars(
                    select(ShipmentLine).where(ShipmentLine.ship_id == ship_id)
                ).all()
                ship_dict = shipment.to_dict()
                ship_dict["lines"] = [ln.to_dict() for ln in lines]
                shipments_map[ship_id] = ship_dict

        def _walk_serial_downstream(serial_no: str) -> None:
            if not serial_no or serial_no in visited_serials:
                return
            visited_serials.add(serial_no)
            serial = session.get(Serial, serial_no)
            if serial:
                serials_map[serial.serial_no] = serial.to_dict()

            ship_lines = session.scalars(
                select(ShipmentLine).where(ShipmentLine.serial_no == serial_no)
            ).all()
            for sl in ship_lines:
                _record_shipment_by_id(sl.ship_id)

        def _walk_po_downstream(po_id: str) -> None:
            if not po_id or po_id in visited_pos:
                return
            visited_pos.add(po_id)
            po = session.get(ProductionOrder, po_id)
            if po:
                production_orders[po.po_id] = po.to_dict()

            # Traverse all serials produced by this PO
            po_serials = session.scalars(
                select(Serial).where(Serial.po_id == po_id)
            ).all()
            for s in po_serials:
                _walk_serial_downstream(s.serial_no)

            # Traverse any downstream lots linked from this PO
            po_out_links = session.scalars(
                select(GenealogyLink).where(GenealogyLink.po_id == po_id)
            ).all()
            for lk in po_out_links:
                _record_link(lk)
                if lk.child_lot_id:
                    _walk_lot_downstream(lk.child_lot_id)
                if lk.serial_no:
                    _walk_serial_downstream(lk.serial_no)

        def _walk_lot_downstream(current_lot_id: str) -> None:
            if not current_lot_id or current_lot_id in visited_lots:
                return
            visited_lots.add(current_lot_id)

            current_lot = session.get(Lot, current_lot_id)
            if current_lot and current_lot.lot_id != root_lot.lot_id:
                downstream_lots[current_lot.lot_id] = current_lot.to_dict()

            # Unpruned traversal (R-05) across all outgoing genealogy links
            outgoing_links = session.scalars(
                select(GenealogyLink).where(GenealogyLink.parent_lot_id == current_lot_id)
            ).all()
            for link in outgoing_links:
                _record_link(link)
                if link.child_lot_id:
                    _walk_lot_downstream(link.child_lot_id)
                if link.po_id:
                    _walk_po_downstream(link.po_id)
                if link.serial_no:
                    _walk_serial_downstream(link.serial_no)

            # Direct serials linked to this lot
            direct_serials = session.scalars(
                select(Serial).where(Serial.lot_id == current_lot_id)
            ).all()
            for s in direct_serials:
                _walk_serial_downstream(s.serial_no)

            # Direct lot shipments
            lot_ship_lines = session.scalars(
                select(ShipmentLine).where(ShipmentLine.lot_id == current_lot_id)
            ).all()
            for sl in lot_ship_lines:
                _record_shipment_by_id(sl.ship_id)

        _walk_lot_downstream(root_lot.lot_id)

        return jsonify({
            "source_lot": root_lot.to_dict(),
            "downstream_lots": list(downstream_lots.values()),
            "production_orders": list(production_orders.values()),
            "serials": list(serials_map.values()),
            "shipments": list(shipments_map.values()),
            "genealogy_links": links_collected,
        }), 200

@trace_bp.get("/links")
def list_genealogy_links():
    with SessionLocal() as session:
        links = session.scalars(
            select(GenealogyLink).order_by(GenealogyLink.created_at.desc())
        ).all()
        by_type: dict[str, int] = {}
        for lk in links:
            lt = lk.link_type or "unknown"
            by_type[lt] = by_type.get(lt, 0) + 1
        return jsonify({
            "count": len(links),
            "by_type": by_type,
            "genealogy_links": [lk.to_dict() for lk in links],
        }), 200
