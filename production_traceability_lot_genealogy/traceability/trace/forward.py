"""Forward trace algorithm for production genealogy (F-06, R-05, R-07)."""

from collections import deque
from typing import Iterable, Optional

from traceability.ids import normalize_uuid
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.backward import TRACE_TIMEOUT_SECONDS, enforce_trace_sla
from traceability.trace.genealogy_link import GenealogyLink


def forward_trace(
    start_lot_id: str,
    genealogy_links: Iterable[GenealogyLink],
    serials: Optional[Iterable[Serial]] = None,
    shipment_lines: Optional[Iterable[ShipmentLine]] = None,
    shipments: Optional[Iterable[Shipment]] = None,
    timeout_seconds: float = TRACE_TIMEOUT_SECONDS,
) -> dict[str, list]:
    """
    Trace a component lot forward to all downstream lots, production orders,
    serials, shipments, and customers recursively without pruning (R-05).
    """
    norm_start_lot = normalize_uuid(start_lot_id, "start_lot_id")

    with enforce_trace_sla(timeout_seconds):
        links = list(genealogy_links)
        serials_by_po: dict[str, list[str]] = {}
        if serials:
            for s in serials:
                serials_by_po.setdefault(s.po_id, []).append(s.serial_no)

        queue: deque[str] = deque([norm_start_lot])
        visited_lots: set[str] = {norm_start_lot}

        discovered_lots: list[str] = [norm_start_lot]
        discovered_orders: list[str] = []
        discovered_serials: list[str] = []

        while queue:
            current_lot = queue.popleft()

            for link in links:
                if link.parent_lot_id != current_lot:
                    continue

                if link.po_id is not None:
                    if link.po_id not in discovered_orders:
                        discovered_orders.append(link.po_id)
                    for serial_no in serials_by_po.get(link.po_id, []):
                        if serial_no not in discovered_serials:
                            discovered_serials.append(serial_no)

                child_lot = link.child_lot_id
                if child_lot is not None:
                    if child_lot not in discovered_lots:
                        discovered_lots.append(child_lot)
                    if child_lot not in visited_lots:
                        visited_lots.add(child_lot)
                        queue.append(child_lot)

                if link.serial_no is not None and link.serial_no not in discovered_serials:
                    discovered_serials.append(link.serial_no)

        affected_shipments: list[str] = []
        affected_customers: list[str] = []

        if shipment_lines is not None:
            affected_lot_set = set(discovered_lots)
            affected_serial_set = set(discovered_serials)
            for line in shipment_lines:
                if line.lot_id in affected_lot_set or line.serial_no in affected_serial_set:
                    if line.ship_id not in affected_shipments:
                        affected_shipments.append(line.ship_id)

            if shipments is not None:
                ship_to_customer = {s.ship_id: s.customer_id for s in shipments}
                for ship_id in affected_shipments:
                    cust_id = ship_to_customer.get(ship_id)
                    if cust_id is not None and cust_id not in affected_customers:
                        affected_customers.append(cust_id)

        return {
            "lots": discovered_lots,
            "production_orders": discovered_orders,
            "serials": discovered_serials,
            "shipments": affected_shipments,
            "customers": affected_customers,
        }