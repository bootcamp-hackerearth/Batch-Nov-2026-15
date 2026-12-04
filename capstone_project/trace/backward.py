from collections import deque


def backward_trace(
    start_node_type,
    start_node_id,
    genealogy_links,
    serials=None
):
    """
    Trace backward from a serial number or finished lot.

    Returns all component lot IDs and production order IDs,
    recursively tracing back to raw materials.
    """

    if start_node_type not in ("serial", "lot"):
        raise ValueError("start_node_type must be 'serial' or 'lot'")

    serials = serials or []

    queue = deque([(start_node_type, start_node_id)])

    visited_lots = set()
    visited_orders = set()
    visited_nodes = set()

    while queue:
        node_type, node_id = queue.popleft()

        if (node_type, node_id) in visited_nodes:
            continue

        visited_nodes.add((node_type, node_id))

        production_order_ids = set()

        if node_type == "serial":
            # Find the production order that created this serial.
            for serial in serials:
                if serial.serial_no == node_id:
                    if serial.po_id is not None:
                        production_order_ids.add(serial.po_id)

            # Also support serials recorded directly in genealogy.
            for link in genealogy_links:
                if link.serial_no == node_id and link.po_id is not None:
                    production_order_ids.add(link.po_id)

        elif node_type == "lot":
            visited_lots.add(node_id)

            # Find the production order that produced this lot.
            for link in genealogy_links:
                if (
                    link.child_lot_id == node_id
                    and link.po_id is not None
                ):
                    production_order_ids.add(link.po_id)

                # Support direct parent-child genealogy links.
                if link.child_lot_id == node_id:
                    if link.parent_lot_id is not None:
                        queue.append(("lot", link.parent_lot_id))

        # For each production order, find its consumed component lots.
        for po_id in production_order_ids:
            if po_id in visited_orders:
                continue

            visited_orders.add(po_id)

            for link in genealogy_links:
                if link.po_id != po_id:
                    continue

                if link.link_type == "consume":
                    if link.parent_lot_id is not None:
                        queue.append(("lot", link.parent_lot_id))

    return {
        "lot_ids": visited_lots,
        "production_order_ids": visited_orders
    }