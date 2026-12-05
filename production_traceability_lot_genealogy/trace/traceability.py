from collections import defaultdict, deque


def build_genealogy_indexes(data):
    children_by_parent = defaultdict(list)
    parents_by_child = defaultdict(list)

    for link in data.get("genealogy_links", []):
        parent_id = link.get("parent_lot_id")
        child_id = link.get("child_lot_id")

        if parent_id and child_id:
            children_by_parent[parent_id].append(child_id)
            parents_by_child[child_id].append(parent_id)

    return children_by_parent, parents_by_child

def get_serial_lot_ids(serial):
    lot_ids = set(serial.get("lot_ids", []))

    if serial.get("lot_id"):
        lot_ids.add(serial["lot_id"])

    return lot_ids


def get_order_lot_ids(data, order):
    lot_ids = set(order.get("lot_ids", []))

    if order.get("lot_id"):
        lot_ids.add(order["lot_id"])

    order_id = order.get("order_id")

    # Include all lots recorded in production consumption
    for record in data.get("consumptions", []):
        if record.get("production_order") == order_id:
            if record.get("lot_id"):
                lot_ids.add(record["lot_id"])

    return lot_ids



def get_descendant_lots(data, starting_lot_id, indexes=None):
    if indexes is None:
        indexes = build_genealogy_indexes(data)

    children_by_parent, _ = indexes

    reached = {starting_lot_id}
    queue = deque([starting_lot_id])

    while queue:
        current_id = queue.popleft()

        for child_id in children_by_parent.get(current_id, []):
            if child_id not in reached:
                reached.add(child_id)
                queue.append(child_id)

    return reached




def get_ancestor_lots(data, starting_lot_ids, indexes=None):
    if indexes is None:
        indexes = build_genealogy_indexes(data)

    _, parents_by_child = indexes

    reached = set(starting_lot_ids)
    queue = deque(starting_lot_ids)

    while queue:
        current_id = queue.popleft()

        for parent_id in parents_by_child.get(current_id, []):
            if parent_id not in reached:
                reached.add(parent_id)
                queue.append(parent_id)

    return reached



def get_affected_records(data, reached_lot_ids):
    affected_order_ids = set()

    # Find orders connected to the reached lots
    for order in data.get("orders", []):
        order_lots = get_order_lot_ids(data, order)

        if order_lots.intersection(reached_lot_ids):
            affected_order_ids.add(order["order_id"])

    # Find serials connected directly to the lots or through orders
    affected_serials = []

    for serial in data.get("serials", []):
        serial_lots = get_serial_lot_ids(serial)

        if (
            serial_lots.intersection(reached_lot_ids)
            or serial.get("order_id") in affected_order_ids
        ):
            affected_serials.append(serial)

    return affected_order_ids, affected_serials


def backward_trace(data):
    serial_no = input(
        "Enter Finished Product Serial Number: "
    ).strip()

    serial = next(
        (item for item in data.get("serials", [])
         if item.get("serial_no") == serial_no),
        None
    )

    if serial is None:
        print("Serial not found")
        return

    order = next(
        (item for item in data.get("orders", [])
         if item.get("order_id") == serial.get("order_id")),
        None
    )

    lot_ids = get_serial_lot_ids(serial)

    if order:
        lot_ids.update(get_order_lot_ids(data, order))

    if not lot_ids:
        print("No raw material lots linked to this serial")
        return

    # Traverse backwards through split and merge genealogy
    indexes = build_genealogy_indexes(data)

    all_lot_ids = get_ancestor_lots(
        data,
        lot_ids,
        indexes
    )

    print("\n--- BACKWARD TRACE ---")
    print("Serial Number:", serial_no)
    print("Production Order:", serial.get("order_id"))

    print("\nRaw Material and Parent Lots:")

    for current_id in sorted(all_lot_ids):
        lot = next(
            (item for item in data.get("lots", [])
             if item.get("lot_id") == current_id),
            None
        )

        if lot:
            print(
                "Lot ID:", lot["lot_id"],
                "| Material:", lot.get("material", "N/A"),
                "| Status:", lot.get("status", "N/A")
            )
        else:
            print("Lot not found:", current_id)


def forward_trace(data):
    lot_id = input("Enter Raw Material Lot ID: ").strip()

    lot = next(
        (item for item in data.get("lots", [])
         if item.get("lot_id") == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    # Traverse forward through split and merge genealogy
    indexes = build_genealogy_indexes(data)

    reached_lot_ids = get_descendant_lots(
        data,
        lot_id,
        indexes
    )

    order_ids, affected_serials = get_affected_records(
        data, reached_lot_ids
    )

    print("\n--- FORWARD TRACE ---")
    print("Starting Raw Material Lot:", lot_id)

    print("\nReached Lots:")
    for current_id in sorted(reached_lot_ids):
        print(current_id)

    print("\nProduction Orders:")
    if order_ids:
        for order_id in sorted(order_ids):
            print(order_id)
    else:
        print("No production orders found")

    print("\nAffected Serials:")

    shipment_ids = set()
    customer_ids = set()

    for serial in affected_serials:
        print(serial["serial_no"])

        for shipment in data.get("shipments", []):
            if shipment.get("serial_no") == serial["serial_no"]:
                shipment_ids.add(shipment["shipment_id"])

                customer_id = shipment.get("customer_id")
                if customer_id:
                    customer_ids.add(customer_id)

    print("\nAffected Shipments:")
    if shipment_ids:
        for shipment_id in sorted(shipment_ids):
            print(shipment_id)
    else:
        print("No affected shipments found")

    print("\nAffected Customers:")
    if customer_ids:
        for customer_id in sorted(customer_ids):
            print(customer_id)
    else:
        print("No affected customers found")


def recall_scope(data):
    lot_id = input("Enter Defective Lot ID: ").strip()

    lot = next(
        (item for item in data.get("lots", [])
         if item.get("lot_id") == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    indexes = build_genealogy_indexes(data)

    reached_lot_ids = get_descendant_lots(
        data,
        lot_id,
        indexes
    )

    order_ids, affected_serials = get_affected_records(
        data, reached_lot_ids
    )

    print("\n--- RECALL SCOPE ---")
    print("Defective Lot:", lot_id)

    print("\nReached Lots:")
    for current_id in sorted(reached_lot_ids):
        print(current_id)

    print("\nAffected Production Orders:")
    for order_id in sorted(order_ids):
        print(order_id)

    print("\nAffected Serials:")
    for serial in affected_serials:
        print(serial["serial_no"])

    print("\nAffected Shipments:")

    customers = set()
    shipment_ids = set()

    for serial in affected_serials:
        for shipment in data.get("shipments", []):
            if shipment.get("serial_no") == serial["serial_no"]:
                shipment_ids.add(shipment["shipment_id"])

                customer_id = shipment.get("customer_id")
                if customer_id:
                    customers.add(customer_id)

    for shipment_id in sorted(shipment_ids):
        print(shipment_id)

    print("\nAffected Customers:")
    if customers:
        for customer_id in sorted(customers):
            print(customer_id)
    else:
        print("No affected customers found")

    # Calculate remaining stock in reached lots
    available_lots = [
        item for item in data.get("lots", [])
        if item.get("lot_id") in reached_lot_ids
        and item.get("status", "Available") == "Available"
    ]

    in_stock_qty = sum(
        float(item.get("quantity", 0))
        for item in available_lots
    )

    shipped_count = sum(
        1 for serial in affected_serials
        if serial.get("shipped", False)
    )

    print("\n--- RECALL SUMMARY ---")
    print("Total Affected Products:", len(affected_serials))
    print("Shipped Products:", shipped_count)
    print("In-Stock Quantity:", in_stock_qty)
