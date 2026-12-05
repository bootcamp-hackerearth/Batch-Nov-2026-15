
from collections import deque


def forward_trace(
    start_lot_id,
    genealogy_links,
    shipment_lines,
    serials=None,
    max_depth=None
):
    """
    Trace every lot and serial produced using the starting lot.

    No depth limit is applied. The visited set prevents infinite
    loops if genealogy contains circular links.
    """

    serials = serials or []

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

        if node_type == "lot":

            # Find every production order or child lot that used this lot.
            for link in genealogy_links:

                if link.parent_lot_id != node_id:
                    continue

                if link.po_id is not None:
                    production_order_ids.add(link.po_id)

                if link.child_lot_id is not None:
                    if link.child_lot_id not in lot_ids:
                        lot_ids.add(link.child_lot_id)
                        queue.append(("lot", link.child_lot_id))

                if link.serial_no is not None:
                    if link.serial_no not in serial_nos:
                        serial_nos.add(link.serial_no)
                        queue.append(("serial", link.serial_no))

            # Find all outputs of the production orders reached above.
            for po_id in list(production_order_ids):

                for link in genealogy_links:

                    if link.po_id != po_id:
                        continue

                    if getattr(link, "link_type", None) != "produce":
                        continue

                    if link.child_lot_id is not None:
                        if link.child_lot_id not in lot_ids:
                            lot_ids.add(link.child_lot_id)
                            queue.append(("lot", link.child_lot_id))

                    if link.serial_no is not None:
                        if link.serial_no not in serial_nos:
                            serial_nos.add(link.serial_no)
                            queue.append(("serial", link.serial_no))

                # Also include serial records belonging to this order.
                for serial in serials:
                    if serial.po_id == po_id:
                        if serial.serial_no not in serial_nos:
                            serial_nos.add(serial.serial_no)
                            queue.append(("serial", serial.serial_no))

        # Find shipments containing this affected lot or serial.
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
