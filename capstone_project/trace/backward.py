
from collections import deque


def backward_trace(
    start_node_type,
    start_node_id,
    genealogy_links,
    serials=None
):
    """
    Trace backward from a finished lot or serial number.

    Finds all component lots and production orders
    used to create the starting finished product.
    """

    if start_node_type not in ("serial", "lot"):
        raise ValueError(
            "start_node_type must be 'serial' or 'lot'"
        )

    serials = serials or []

    queue = deque([(start_node_type, start_node_id)])

    visited_nodes = set()
    visited_lots = set()
    visited_orders = set()

    while queue:
        node_type, node_id = queue.popleft()

        if (node_type, node_id) in visited_nodes:
            continue

        visited_nodes.add((node_type, node_id))

        if node_type == "serial":

            # Find the production order for this serial.
            for serial in serials:
                if (
                    serial.serial_no == node_id
                    and serial.po_id is not None
                ):
                    visited_orders.add(serial.po_id)

            # Also check genealogy records.
            for link in genealogy_links:
                if (
                    link.serial_no == node_id
                    and link.po_id is not None
                ):
                    visited_orders.add(link.po_id)

        elif node_type == "lot":

            visited_lots.add(node_id)

            for link in genealogy_links:

                # Find the order that produced this lot.
                if (
                    link.link_type == "produce"
                    and link.child_lot_id == node_id
                    and link.po_id is not None
                ):
                    visited_orders.add(link.po_id)

                # Reverse split and merge relationships.
                if (
                    link.child_lot_id == node_id
                    and link.parent_lot_id is not None
                    and link.link_type in ("split", "merge")
                ):
                    queue.append(("lot", link.parent_lot_id))

        # Find component lots consumed by each discovered order.
        for po_id in list(visited_orders):

            for link in genealogy_links:
                if (
                    link.po_id == po_id
                    and link.link_type == "consume"
                    and link.parent_lot_id is not None
                ):
                    queue.append(("lot", link.parent_lot_id))

    return {
        "lot_ids": visited_lots,
        "production_order_ids": visited_orders
    }
