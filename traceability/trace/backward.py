
from collections import deque


def backward_trace(
    serial_number,
    lots,
    genealogy_links,
    consumptions,
    serials
):
    """
    Trace a finished product backwards to its component lots
    and production orders.
    """

    # Find the starting serial.
    start_serial = next(
        (s for s in serials
         if s.serial_number == serial_number),
        None
    )

    if start_serial is None:
        raise ValueError("Serial number not found")

    visited_lots = set()
    visited_orders = set()

    component_lots = set()
    production_orders = set()

    queue = deque([
        (start_serial.lot_id, start_serial.production_order)
    ])

    while queue:
        current_lot_id, production_order = queue.popleft()

        if production_order in visited_orders:
            continue

        visited_orders.add(production_order)
        production_orders.add(production_order)

        # Find all component lots consumed by this order.
        for consumption in consumptions:

            if consumption.production_order != production_order:
                continue

            component_id = consumption.lot_id

            if component_id in visited_lots:
                continue

            visited_lots.add(component_id)
            component_lots.add(component_id)

            # Follow genealogy backwards to parent lots.
            genealogy_queue = deque([component_id])

            while genealogy_queue:
                child_id = genealogy_queue.popleft()

                for link in genealogy_links:

                    if link.child_lot_id != child_id:
                        continue

                    parent_id = link.parent_lot_id

                    if parent_id not in visited_lots:
                        visited_lots.add(parent_id)
                        component_lots.add(parent_id)
                        genealogy_queue.append(parent_id)

            # Check whether this component lot was itself
            # produced by another production order.
            for previous_serial in serials:

                if previous_serial.lot_id == component_id:
                    queue.append((
                        component_id,
                        previous_serial.production_order
                    ))

    lot_lookup = {lot.lot_id: lot for lot in lots}

    return {
        "serial_number": serial_number,
        "production_orders": sorted(production_orders),
        "component_lots": [
            lot_lookup[lot_id]
            for lot_id in component_lots
            if lot_id in lot_lookup
        ]
    }
