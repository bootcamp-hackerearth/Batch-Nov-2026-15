

def backward_trace(data):
    serial_no = input("Enter Finished Product Serial Number: ").strip()

    serial = next(
        (item for item in data["serials"]
         if item["serial_no"] == serial_no),
        None
    )

    if serial is None:
        print("Serial not found")
        return

    order = next(
        (item for item in data["orders"]
         if item["order_id"] == serial["order_id"]),
        None
    )

    # Support multiple raw material lots
    lot_ids = serial.get("lot_ids", [])

    # Support existing records with a single lot_id
    if not lot_ids and serial.get("lot_id"):
        lot_ids = [serial["lot_id"]]

    print("\n--- BACKWARD TRACE ---")
    print("Serial Number:", serial_no)

    if order:
        print("Production Order:", order["order_id"])

        # Include order-level lot references if available
        order_lot_ids = order.get("lot_ids", [])
        if order_lot_ids:
            lot_ids = list(set(lot_ids + order_lot_ids))

    print("\nRaw Material Lots:")

    if not lot_ids:
        print("No raw material lots linked to this serial")
        return

    for lot_id in lot_ids:
        lot = next(
            (item for item in data["lots"]
             if item["lot_id"] == lot_id),
            None
        )

        if lot:
            print("Lot ID:", lot["lot_id"])
            print("Material:", lot["material"])
        else:
            print("Lot not found:", lot_id)



def forward_trace(data):
    lot_id = input("Enter Raw Material Lot ID: ").strip()

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    print("\n--- FORWARD TRACE ---")
    print("Raw Material Lot:", lot_id)

    affected = [
        serial for serial in data["serials"]
        if serial.get("lot_id") == lot_id
        or lot_id in serial.get("lot_ids", [])
    ]

    if not affected:
        print("No finished products found")
        return

    order_ids = set()
    shipment_ids = set()
    customer_ids = set()

    for serial in affected:
        print("\nAffected Serial:", serial["serial_no"])

        order_ids.add(serial["order_id"])

        for shipment in data["shipments"]:
            if shipment["serial_no"] == serial["serial_no"]:
                shipment_ids.add(shipment["shipment_id"])

                if shipment.get("customer_id"):
                    customer_ids.add(shipment["customer_id"])

    print("\nProduction Orders:")
    for order_id in sorted(order_ids):
        print(order_id)

    print("\nAffected Shipments:")
    for shipment_id in sorted(shipment_ids):
        print(shipment_id)

    print("\nAffected Customers:")
    for customer_id in sorted(customer_ids):
        print(customer_id)




def recall_scope(data):
    lot_id = input("Enter Defective Lot ID: ").strip()

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    # Find all downstream lots using genealogy links
    reached_lot_ids = {lot_id}
    queue = [lot_id]

    while queue:
        current_lot = queue.pop(0)

        for link in data.get("genealogy_links", []):
            if link.get("parent_lot_id") == current_lot:
                child_id = link.get("child_lot_id")

                if child_id and child_id not in reached_lot_ids:
                    reached_lot_ids.add(child_id)
                    queue.append(child_id)

    # Find serials linked to any reached lot
    affected = [
        serial for serial in data["serials"]
        if serial.get("lot_id") in reached_lot_ids
        or any(
            item in reached_lot_ids
            for item in serial.get("lot_ids", [])
        )
    ]

    print("\n--- RECALL SCOPE ---")
    print("Defective Lot:", lot_id)

    print("\nReached Lots:")
    for reached_id in sorted(reached_lot_ids):
        print(reached_id)

    print("\nAffected Serials:")
    for serial in affected:
        print(serial["serial_no"])

    print("\nAffected Shipments:")
    customers = set()

    for serial in affected:
        for shipment in data["shipments"]:
            if shipment.get("serial_no") == serial["serial_no"]:
                print(shipment["shipment_id"])

                customer_id = shipment.get("customer_id")
                if customer_id:
                    customers.add(customer_id)

    print("\nAffected Customers:")
    if customers:
        for customer_id in sorted(customers):
            print(customer_id)
    else:
        print("No affected customers found")

    # Calculate quantity across reached available lots
    available_lots = [
        item for item in data["lots"]
        if item["lot_id"] in reached_lot_ids
        and item.get("status", "Available") == "Available"
    ]

    in_stock_qty = sum(
        float(item.get("quantity", 0))
        for item in available_lots
    )

    shipped_count = sum(
        1 for serial in affected
        if serial.get("shipped", False)
    )

    print("\n--- RECALL SUMMARY ---")
    print("Total Affected Products:", len(affected))
    print("Shipped Products:", shipped_count)
    print("In-Stock Quantity:", in_stock_qty)

