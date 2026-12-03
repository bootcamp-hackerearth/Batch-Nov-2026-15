
from collections import deque


def forward_trace(
    start_lot_id,
    lots,
    genealogy_links,
    consumptions,
    serials,
    shipment_items,
    shipments
):
    """
    Trace a component lot forward to production orders,
    finished goods, shipments and customers.
    """

    visited_lots = set()
    production_orders = set()
    serial_numbers = set()
    shipment_ids = set()
    customers = set()

    queue = deque([start_lot_id])

    lot_lookup = {lot.lot_id: lot for lot in lots}
    shipment_lookup = {
        shipment.shipment_id: shipment
        for shipment in shipments
    }

    while queue:
        current_lot_id = queue.popleft()

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)

        # Follow genealogy from parent to child.
        for link in genealogy_links:

            if link.parent_lot_id == current_lot_id:
                if link.child_lot_id not in visited_lots:
                    queue.append(link.child_lot_id)

        # Find production orders consuming this lot.
        for consumption in consumptions:

            if consumption.lot_id != current_lot_id:
                continue

            order = consumption.production_order
            production_orders.add(order)

            # Find finished goods produced by this order.
            for serial in serials:

                if serial.production_order != order:
                    continue

                serial_numbers.add(serial.serial_number)

                # Include the finished goods lot.
                if serial.lot_id not in visited_lots:
                    queue.append(serial.lot_id)

        # Find shipments containing this lot directly.
        for item in shipment_items:

            if item.lot_id == current_lot_id:
                shipment_ids.add(item.shipment_id)

            if item.serial_number in serial_numbers:
                shipment_ids.add(item.shipment_id)

    # Build shipment and customer results.
    shipment_results = []

    for shipment_id in shipment_ids:

        shipment = shipment_lookup.get(shipment_id)

        if shipment is None:
            continue

        shipment_results.append(shipment)
        customers.add(shipment.customer_id)

    return {
        "production_orders": sorted(production_orders),
        "serials": sorted(serial_numbers),
        "shipments": shipment_results,
        "customers": sorted(customers),
        "reached_lot_ids": visited_lots
    }
