
from datetime import datetime, timezone
from models import Shipment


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

    # R-02: Prevent shipment of products linked to held lots
    lot_ids = set()

    if serial.get("lot_id"):
        lot_ids.add(serial["lot_id"])

    lot_ids.update(serial.get("lot_ids", []))

    for lot_id in lot_ids:
        lot = next(
            (item for item in data["lots"]
             if item["lot_id"] == lot_id),
            None
        )

        if lot and lot.get("status", "Available") == "Hold":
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


def view_shipments(data):
    if not data["shipments"]:
        print("No shipments available")
        return

    print("\n--- SHIPMENT RECORDS ---")

    for shipment in data["shipments"]:
        print("--------------------------------")
        print("Shipment ID:", shipment["shipment_id"])
        print("Serial Number:", shipment["serial_no"])
        print("Customer ID:", shipment.get("customer_id", "N/A"))
        print("Shipment Date:",
              shipment.get("ship_date",
                           shipment.get("shipment_date", "N/A")))


def shipment_menu(data):
    while True:
        print("\n--- SHIPMENT MANAGEMENT ---")
        print("1. Create Shipment")
        print("2. View Shipments")
        print("3. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_shipment(data)
        elif choice == "2":
            view_shipments(data)
        elif choice == "3":
            break
        else:
            print("Invalid choice")
