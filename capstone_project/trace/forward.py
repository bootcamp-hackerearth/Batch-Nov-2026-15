
from collections import deque


RECALL_MAX_DEPTH = 20


def forward_trace(
    start_lot_id,
    genealogy_links,
    shipment_lines,
    serials=None,
    max_depth=RECALL_MAX_DEPTH
):
    """
    Trace forward from a raw material lot.

    Finds:
    - Lots created through split/merge operations
    - Production orders consuming the affected lots
    - Finished lots produced by those orders
    - Serials registered against those orders
    - Shipments containing affected lots or serials
    """

    serials = serials or []

    queue = deque([("lot", start_lot_id, 0)])
    visited = set()

    lot_ids = {start_lot_id}
    serial_nos = set()
    production_order_ids = set()
    shipment_ids = set()

    while queue:
        node_type, node_id, depth = queue.popleft()

        if (node_type, node_id) in visited:
            continue

        visited.add((node_type, node_id))

        # Find shipments containing this lot or serial.
        for line in shipment_lines:
            if (
                node_type == "lot"
                and line.lot_id == node_id
            ):
                shipment_ids.add(line.ship_id)

            elif (
                node_type == "serial"
                and line.serial_no == node_id
            ):
                shipment_ids.add(line.ship_id)

        if depth >= max_depth:
            continue

        if node_type == "lot":

            # Follow direct lot relationships, such as split and merge.
            for link in genealogy_links:
                if (
                    link.parent_lot_id == node_id
                    and link.child_lot_id is not None
                    and link.link_type in ("split", "merge")
                ):
                    child_id = link.child_lot_id

                    if child_id not in lot_ids:
                        lot_ids.add(child_id)
                        queue.append(("lot", child_id, depth + 1))

            # Find production orders that consumed this lot.
            consuming_orders = {
                link.po_id
                for link in genealogy_links
                if (
                    link.link_type == "consume"
                    and link.parent_lot_id == node_id
                    and link.po_id is not None
                )
            }

            for po_id in consuming_orders:
                production_order_ids.add(po_id)

                # Find finished lots and serials from this order.
                for link in genealogy_links:
                    if link.po_id != po_id:
                        continue

                    if (
                        link.link_type == "produce"
                        and link.child_lot_id is not None
                    ):
                        child_id = link.child_lot_id

                        if child_id not in lot_ids:
                            lot_ids.add(child_id)
                            queue.append(
                                ("lot", child_id, depth + 1)
                            )

                    if link.serial_no is not None:
                        if link.serial_no not in serial_nos:
                            serial_nos.add(link.serial_no)
                            queue.append(
                                ("serial", link.serial_no, depth + 1)
                            )

                # Also find serials stored in the Serial table.
                for serial in serials:
                    if serial.po_id == po_id:
                        if serial.serial_no not in serial_nos:
                            serial_nos.add(serial.serial_no)
                            queue.append(
                                ("serial", serial.serial_no, depth + 1)
                            )

    return {
        "lot_ids": lot_ids,
        "serial_nos": serial_nos,
        "production_order_ids": production_order_ids,
        "shipment_ids": shipment_ids
    }
