
from sqlalchemy import select

from database import SessionLocal
from lots.lot import Lot
from production.orders import ProductionOrder
from trace.geneaology import GenealogyLink
from serials.serial import Serial
from shipments.shipment import Shipment
from shipments.shipment_line import ShipmentLine


with SessionLocal() as session:

    print("\n========== LOTS ==========")

    lots = session.scalars(select(Lot)).all()

    for lot in lots:
        print(
            f"Lot: {lot.lot_number} | "
            f"Item: {lot.item_id} | "
            f"Quantity: {lot.quantity} | "
            f"Status: {lot.status}"
        )

    print("\n========== PRODUCTION ORDERS ==========")

    orders = session.scalars(select(ProductionOrder)).all()

    for order in orders:
        print(
            f"PO: {order.po_id} | "
            f"Item: {order.item_id} | "
            f"Planned: {order.qty_planned} | "
            f"Good: {order.qty_good} | "
            f"Finished: {order.finished_at}"
        )

    print("\n========== GENEALOGY LINKS ==========")

    links = session.scalars(select(GenealogyLink)).all()

    lot_map = {lot.lot_id: lot.lot_number for lot in lots}

    if not links:
        print("NO GENEALOGY RECORDS FOUND")

    for link in links:
        print(
            f"Type: {link.link_type} | "
            f"Parent lot: {lot_map.get(link.parent_lot_id, link.parent_lot_id)} | "
            f"Child lot: {lot_map.get(link.child_lot_id, link.child_lot_id)} | "
            f"PO: {link.po_id} | "
            f"Serial: {link.serial_no} | "
            f"Quantity: {link.qty}"
        )

    print("\n========== SERIALS ==========")

    serials = session.scalars(select(Serial)).all()

    for serial in serials:
        print(
            f"Serial: {serial.serial_no} | "
            f"PO: {serial.po_id} | "
            f"Item: {serial.item_id} | "
            f"Status: {serial.status}"
        )

    print("\n========== SHIPMENT LINES ==========")

    lines = session.scalars(select(ShipmentLine)).all()

    for line in lines:
        print(
            f"Shipment: {line.ship_id} | "
            f"Lot: {lot_map.get(line.lot_id, line.lot_id)} | "
            f"Serial: {line.serial_no} | "
            f"Quantity: {line.qty}"
        )

    print("\n========== SHIPMENTS ==========")

    shipments = session.scalars(select(Shipment)).all()

    for shipment in shipments:
        print(
            f"Shipment: {shipment.ship_id} | "
            f"Customer: {shipment.customer_id}"
        )

print("\nDatabase inspection completed.")
