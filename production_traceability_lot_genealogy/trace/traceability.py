
def backward_trace(data):
    serial_no = input("Enter Finished Product Serial Number: ")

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

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == serial["lot_id"]),
        None
    )

    print("\n--- BACKWARD TRACE ---")
    print("Serial Number:", serial_no)

    if order:
        print("Production Order:", order["order_id"])

    if lot:
        print("Raw Material Lot:", lot["lot_id"])
        print("Material:", lot["material"])


def forward_trace(data):
    lot_id = input("Enter Raw Material Lot ID: ")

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
        if serial["lot_id"] == lot_id
    ]

    if not affected:
        print("No finished products found")
        return

    for serial in affected:
        print("Affected Serial:", serial["serial_no"])


def recall_scope(data):
    lot_id = input("Enter Defective Lot ID: ")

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
        if serial["lot_id"] == lot_id
    ]

    print("\n--- RECALL SCOPE ---")
    print("Defective Lot:", lot_id)

    print("\nAffected Serials:")

    for serial in affected:
        print(serial["serial_no"])

    print("\nAffected Shipments:")

    for serial in affected:
        if serial["shipped"]:
            for shipment in data["shipments"]:
                if shipment["serial_no"] == serial["serial_no"]:
                    print(shipment["shipment_id"])

    shipped_count = sum(
        1 for serial in affected if serial["shipped"]
    )

    stock_count = len(affected) - shipped_count

    print("\nTotal Affected Products:", len(affected))
    print("Shipped Products:", shipped_count)
    print("Products in Stock:", stock_count)
