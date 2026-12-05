
from datetime import datetime, timezone
from models import Shipment


def get_serial_lot_ids(serial):
    lot_ids = set()

    if serial.get("lot_id"):
        lot_ids.add(serial["lot_id"])

    lot_ids.update(serial.get("lot_ids", []))

    return lot_ids


def is_linked_to_held_lot(data, serial):
    lot_ids = get_serial_lot_ids(serial)

    for lot_id in lot_ids:
        lot = next(
            (item for item in data["lots"]
             if item["lot_id"] == lot_id),
            None
        )

        if lot and lot.get("status", "Available") == "Hold":
            return True

    return False


def create_shipment(data):
    shipment_id = input("Enter Shipment ID: ").strip()

    if not shipment_id:
        print("Shipment ID cannot be empty!")
        return

    if any(item["shipment_id"] == shipment_id
           for item in data["shipments"]):
        print("Shipment already exists!")
        return

    serial_no = input("Enter Serial Number: ").strip()

    serial = next(
        (item for item in data["serials"]
         if item["serial_no"] == serial_no),
        None
    )

    if serial is None:
        print("Serial not found!")
        return

    if serial.get("shipped", False):
        print("Serial already shipped!")
        return

    if is_linked_to_held_lot(data, serial):
        print("Shipment rejected: Product is linked to a HOLD lot!")
        return

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("Customer ID cannot be empty!")
        return

    shipment = Shipment(shipment_id, serial_no)
    shipment_date = datetime.now(timezone.utc).isoformat()

    data["shipments"].append({
        "shipment_id": shipment.shipment_id,
        "serial_no": shipment.serial_no,
        "customer_id": customer_id,
        "ship_date": shipment_date,
        "shipment_date": shipment_date
    })

    serial["shipped"] = True

    print("Shipment created successfully!")


def create_bulk_lot_shipment(data):
    shipment_id = input("Enter Shipment ID: ").strip()

    if not shipment_id:
        print("Shipment ID cannot be empty!")
        return

    if any(item["shipment_id"] == shipment_id
           for item in data["shipments"]):
        print("Shipment already exists!")
        return

    lot_id = input("Enter Lot ID: ").strip()

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == lot_id),
        None
    )

    if lot is None:
        print("Lot not found!")
        return

    if lot.get("status", "Available") == "Hold":
        print("Bulk shipment rejected: Lot is on HOLD!")
        return

    try:
        quantity = int(input("Enter Shipment Quantity: ").strip())

        if quantity <= 0:
            print("Quantity must be positive!")
            return

    except ValueError:
        print("Invalid quantity!")
        return

    # Find eligible serials linked to this lot.
    eligible_serials = []

    for serial in data["serials"]:
        if lot_id not in get_serial_lot_ids(serial):
            continue

        if serial.get("shipped", False):
            continue

        if is_linked_to_held_lot(data, serial):
            continue

        eligible_serials.append(serial)

    if quantity > len(eligible_serials):
        print(
            "Insufficient eligible serials!",
            "Available:", len(eligible_serials)
        )
        return

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("Customer ID cannot be empty!")
        return

    # Select the requested number of eligible serials.
    selected_serials = eligible_serials[:quantity]

    shipment_date = datetime.now(timezone.utc).isoformat()

    # Create one shipment record per serial, sharing one shipment ID.
    for serial in selected_serials:
        data["shipments"].append({
            "shipment_id": shipment_id,
            "serial_no": serial["serial_no"],
            "lot_id": lot_id,
            "customer_id": customer_id,
            "ship_date": shipment_date,
            "shipment_date": shipment_date
        })

        serial["shipped"] = True

    print("\nBulk shipment created successfully!")
    print("Shipment ID:", shipment_id)
    print("Lot ID:", lot_id)
    print("Customer ID:", customer_id)
    print("Total serials shipped:", len(selected_serials))


def view_shipments(data):
    if not data["shipments"]:
        print("No shipments available")
        return

    print("\n--- SHIPMENT RECORDS ---")

    for shipment in data["shipments"]:
        print("--------------------------------")
        print("Shipment ID:", shipment["shipment_id"])
        print("Serial Number:", shipment["serial_no"])
        print("Lot ID:", shipment.get("lot_id", "N/A"))
        print("Customer ID:", shipment.get("customer_id", "N/A"))
        print(
            "Shipment Date:",
            shipment.get(
                "ship_date",
                shipment.get("shipment_date", "N/A")
            )
        )


def shipment_menu(data):
    while True:
        print("\n--- SHIPMENT MANAGEMENT ---")
        print("1. Create Single Shipment")
        print("2. Bulk Lot Shipment")
        print("3. View Shipments")
        print("4. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_shipment(data)
        elif choice == "2":
            create_bulk_lot_shipment(data)
        elif choice == "3":
            view_shipments(data)
        elif choice == "4":
            break
        else:
            print("Invalid choice")
