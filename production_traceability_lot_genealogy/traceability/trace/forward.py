
"""Forward trace algorithm for production genealogy."""

from collections import deque
from typing import Iterable

from traceability.trace.genealogy_link import GenealogyLink


def forward_trace(
    start_lot_id: int,
    genealogy_links: Iterable[GenealogyLink],
) -> dict[str, list]:
    """
    Trace a lot forward to its downstream lots,
    production orders, and serial numbers.

    Args:
        start_lot_id: ID of the starting parent lot.
        genealogy_links: Collection of genealogy relationships.

    Returns:
        A dictionary containing discovered lots,
        production orders, and serial numbers.
    """

    queue = deque([start_lot_id])
    visited = {start_lot_id}

    discovered_lots = [start_lot_id]
    discovered_orders = []
    discovered_serials = []

    while queue:
        current_lot = queue.popleft()

        for link in genealogy_links:

            # Find links where the current lot is the parent.
            if link.parent_lot_id != current_lot:
                continue

            # Record the associated production order.
            if (
                link.po_id is not None
                and link.po_id not in discovered_orders
            ):
                discovered_orders.append(link.po_id)

            # Record the downstream child lot.
            child_lot = link.child_lot_id

            if child_lot is not None:
                if child_lot not in discovered_lots:
                    discovered_lots.append(child_lot)

                if child_lot not in visited:
                    visited.add(child_lot)
                    queue.append(child_lot)

            # Record the associated serial number.
            if (
                link.serial_no is not None
                and link.serial_no not in discovered_serials
            ):
                discovered_serials.append(link.serial_no)

    return {
        "lots": discovered_lots,
        "production_orders": discovered_orders,
        "serials": discovered_serials,
    }
