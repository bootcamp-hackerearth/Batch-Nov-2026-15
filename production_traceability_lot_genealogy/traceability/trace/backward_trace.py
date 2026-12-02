# Backward Trace (F-06)

def backward_trace(start_node, genealogy_links):
    
    queue = [start_node]
    visited = set()

    lots = set()
    production_orders = set()

    while queue:

        node = queue.pop(0)

        if node in visited:
            continue

        visited.add(node)

        # Find genealogy links where child matches current node
        for link in genealogy_links:

            child_lot = link.child_lot_id
            serial_no = link.serial_no

            if child_lot != node and serial_no != node:
                continue

            parent_lot = link.parent_lot_id
            po_id = link.po_id

            # Record production order
            if po_id is not None:
                production_orders.add(po_id)

            # Record and visit parent lot
            if parent_lot is not None:

                lots.add(parent_lot)

                if parent_lot not in visited:
                    queue.append(parent_lot)

    return {
        "lots": lots,
        "production_orders": production_orders
    }