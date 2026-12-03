
from collections import deque


def backward_trace(start_node_type, start_node_id, genealogy_links):
    """
    Trace backward from a serial number or lot ID.

    Args:
        start_node_type: "serial" or "lot"
        start_node_id: Starting serial number or lot ID
        genealogy_links: Collection of GenealogyLink records

    Returns:
        Dictionary containing visited lot IDs and production order IDs.
    """

    if start_node_type not in ("serial", "lot"):
        raise ValueError("start_node_type must be 'serial' or 'lot'")

    queue = deque([(start_node_type, start_node_id)])
    visited = set()

    visited_lots = set()
    visited_production_orders = set()

    while queue:
        node_type, node_id = queue.popleft()

        if (node_type, node_id) in visited:
            continue

        visited.add((node_type, node_id))

        if node_type == "lot":
            visited_lots.add(node_id)

        for link in genealogy_links:

            # Find genealogy links where the current node is the child
            if node_type == "serial":
                is_child = link.serial_no == node_id
            else:
                is_child = link.child_lot_id == node_id

            if not is_child:
                continue

            # Record the production order
            if link.po_id is not None:
                visited_production_orders.add(link.po_id)

            # Add the parent lot to the queue
            if link.parent_lot_id is not None:
                parent_node = ("lot", link.parent_lot_id)

                if parent_node not in visited:
                    queue.append(parent_node)

    return {
        "lot_ids": visited_lots,
        "production_order_ids": visited_production_orders
    }
