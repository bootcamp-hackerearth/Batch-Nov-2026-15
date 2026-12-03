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

        for link in genealogy_links:

            if (
                link.child_lot_id != node
                and link.serial_no != node
            ):
                continue

            if link.po_id:
                production_orders.add(link.po_id)

            if link.parent_lot_id:
                lots.add(link.parent_lot_id)

                if link.parent_lot_id not in visited:
                    queue.append(link.parent_lot_id)

    return {
        "lots": list(lots),
        "production_orders": list(production_orders)
    }