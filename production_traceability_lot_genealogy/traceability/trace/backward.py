"""Backward trace algorithm for production genealogy (F-06)."""

from collections import deque
from typing import Iterable, Optional

from traceability.serials.serial import Serial
from traceability.trace.genealogy_link import GenealogyLink


def backward_trace(
    start_node: str | int,
    genealogy_links: Iterable[GenealogyLink],
    serials: Optional[Iterable[Serial]] = None,
) -> dict[str, list]:
    """
    Trace a serial number or lot backwards to its parent lots
    and associated production orders, recursively up to raw material.
    """
    links = list(genealogy_links)
    serial_po_map: dict[str, int] = (
        {s.serial_no: s.po_id for s in serials} if serials else {}
    )

    queue: deque[tuple[str, str | int]] = deque()
    visited: set[tuple[str, str | int]] = set()

    if isinstance(start_node, str):
        queue.append(("SERIAL", start_node))
        visited.add(("SERIAL", start_node))
        if start_node in serial_po_map:
            po_id = serial_po_map[start_node]
            queue.append(("PO", po_id))
            visited.add(("PO", po_id))
    else:
        queue.append(("LOT", start_node))
        visited.add(("LOT", start_node))

    discovered_lots: list[int] = []
    discovered_orders: list[int] = []

    while queue:
        node_type, node_id = queue.popleft()

        for link in links:
            matched = False

            if node_type == "SERIAL" and link.serial_no == node_id:
                matched = True
            elif node_type == "LOT" and link.child_lot_id == node_id:
                matched = True
            elif (
                node_type == "PO"
                and link.po_id == node_id
                and link.parent_lot_id is not None
            ):
                matched = True

            if not matched:
                continue

            if link.po_id is not None:
                if link.po_id not in discovered_orders:
                    discovered_orders.append(link.po_id)
                if ("PO", link.po_id) not in visited:
                    visited.add(("PO", link.po_id))
                    queue.append(("PO", link.po_id))

            parent_lot = link.parent_lot_id
            if parent_lot is not None:
                if parent_lot not in discovered_lots:
                    discovered_lots.append(parent_lot)
                if ("LOT", parent_lot) not in visited:
                    visited.add(("LOT", parent_lot))
                    queue.append(("LOT", parent_lot))

    return {
        "lots": discovered_lots,
        "production_orders": discovered_orders,
    }