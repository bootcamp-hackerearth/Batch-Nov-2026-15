from traceability.trace.genealogy_link import GenealogyLink

def forward_trace(session, lot_id):

    queue = [lot_id]

    visited_lots = []
    serials = []
    production_orders = []

    while queue:

        current_lot = queue.pop(0)

        if current_lot in visited_lots:
            continue

        visited_lots.append(current_lot)

        links = session.query(GenealogyLink).filter(
            GenealogyLink.parent_lot_id == current_lot
        ).all()

        for link in links:

            if link.child_lot_id:
                queue.append(link.child_lot_id)

            if link.serial_no:
                serials.append(link.serial_no)

            if link.po_id:
                production_orders.append(link.po_id)

    return {
        "lots": visited_lots,
        "serials": list(set(serials)),
        "production_orders": list(set(production_orders))
    }