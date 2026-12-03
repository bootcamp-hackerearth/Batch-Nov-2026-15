
"""Backward trace algorithm for production genealogy."""

from collections import deque
from typing import Iterable

from traceability.trace.genealogy_link import GenealogyLink


def backward_trace(
    start_node: str | int,
    genealogy_links: Iterable[GenealogyLink],
) -> dict[str, list]:
    """
    Trace a serial number or lot backwards to its parent lots
    and associated production orders.

    Args:
        start_node: Starting serial number or lot ID.
        genealogy_links: Collection of genealogy relationships.

    Returns:
        A dictionary containing discovered lot IDs and
        production order IDs.
    """

    queue = deque([start_node])
    visited = {start_node}

    discovered_lots = []
    discovered_orders = []

    while queue:
        current_node = queue.popleft()

        for link in genealogy_links:

            # Find links where the current node is the child.
            is_matching_lot = link.child_lot_id == current_node
            is_matching_serial = link.serial_no == current_node

            if not (is_matching_lot or is_matching_serial):
                continue

            # Record the associated production order.
            if (
                link.po_id is not None
                and link.po_id not in discovered_orders
            ):
                discovered_orders.append(link.po_id)

            # Add the parent lot to the backward trace.
            parent_lot = link.parent_lot_id

            if parent_lot is not None:
                if parent_lot not in discovered_lots:
                    discovered_lots.append(parent_lot)

                if parent_lot not in visited:
                    visited.add(parent_lot)
                    queue.append(parent_lot)

    return {
        "lots": discovered_lots,
        "production_orders": discovered_orders,
    }
