
from collections import deque


def forward_trace(start_lot_id, genealogy_links, shipment_lines):
    """
    Trace forward from a lot through child lots and serial numbers.

    Returns the reached lots, serials, production orders, and shipments.
    """

    queue = deque([("lot", start_lot_id)])
    visited = set()

    lot_ids = {start_lot_id}
    serial_nos = set()
    production_order_ids = set()
    shipment_ids = set()

    while queue:
        node_type, node_id = queue.popleft()

        if (node_type, node_id) in visited:
            continue

        visited.add((node_type, node_id))

        # Find links where the current lot is the parent
        if node_type == "lot":
            for link in genealogy_links:
                if link.parent_lot_id != node_id:
                    continue

                if link.po_id is not None:
                    production_order_ids.add(link.po_id)

                if link.child_lot_id is not None:
                    lot_ids.add(link.child_lot_id)
                    queue.append(("lot", link.child_lot_id))

                if link.serial_no is not None:
                    serial_nos.add(link.serial_no)
                    queue.append(("serial", link.serial_no))

        # Find shipments containing the reached lot or serial
        for line in shipment_lines:
            if (
                (node_type == "lot" and line.lot_id == node_id)
                or
                (node_type == "serial" and line.serial_no == node_id)
            ):
                shipment_ids.add(line.ship_id)

    return {
        "lot_ids": lot_ids,
        "serial_nos": serial_nos,
        "production_order_ids": production_order_ids,
        "shipment_ids": shipment_ids
    }
