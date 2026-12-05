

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

    affected = [
        serial for serial in data["serials"]
        if serial.get("lot_id") == lot_id
        or lot_id in serial.get("lot_ids", [])
    ]

    print("\n--- RECALL SCOPE ---")
    print("Defective Lot:", lot_id)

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

    shipped_count = sum(
        1 for serial in affected
        if serial.get("shipped", False)
    )

    print("\nTotal Affected Products:", len(affected))
    print("Shipped Products:", shipped_count)
