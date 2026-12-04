from collections import deque


RECALL_MAX_DEPTH = 20


def forward_trace(
    start_lot_id,
    genealogy_links,
    shipment_lines,
    serials=None,
    max_depth=RECALL_MAX_DEPTH
):
    serials = serials or []

    queue = deque([( "lot", start_lot_id, 0)])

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

        if depth >= max_depth:
            continue

        if node_type == "lot":

            for link in genealogy_links:

                if link.parent_lot_id != node_id:
                    continue

                if link.po_id is not None:
                    production_order_ids.add(link.po_id)

                if link.child_lot_id is not None:
                    if link.child_lot_id not in lot_ids:
                        lot_ids.add(link.child_lot_id)
                        queue.append(
                            ("lot", link.child_lot_id, depth + 1)
                        )

                if link.serial_no is not None:
                    serial_nos.add(link.serial_no)
                    queue.append(
                        ("serial", link.serial_no, depth + 1)
                    )

            for po_id in list(production_order_ids):

                for link in genealogy_links:

                    if link.po_id != po_id:
                        continue

                    if (
                        getattr(link, "link_type", None) == "produce"
                        and link.child_lot_id is not None
                    ):
                        if link.child_lot_id not in lot_ids:
                            lot_ids.add(link.child_lot_id)
                            queue.append(
                                ("lot", link.child_lot_id, depth + 1)
                            )

                    if link.serial_no is not None:
                        if link.serial_no not in serial_nos:
                            serial_nos.add(link.serial_no)
                            queue.append(
                                ("serial", link.serial_no, depth + 1)
                            )

                for serial in serials:
                    if serial.po_id == po_id:
                        if serial.serial_no not in serial_nos:
                            serial_nos.add(serial.serial_no)
                            queue.append(
                                ("serial", serial.serial_no, depth + 1)
                            )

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