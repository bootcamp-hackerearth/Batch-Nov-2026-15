
from datetime import datetime, timezone
from models import Shipment


def create_shipment(data):
    shipment_id = input("Enter Shipment ID: ").strip()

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
        print("Serial not found")
        return

    if serial.get("shipped", False):
        print("Serial already shipped")
        return

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("Customer ID cannot be empty!")
        return

    shipment = Shipment(shipment_id, serial_no)

    data["shipments"].append({
        "shipment_id": shipment.shipment_id,
        "serial_no": shipment.serial_no,
        "customer_id": customer_id,
        "shipment_date": datetime.now(timezone.utc).isoformat()
    })

    serial["shipped"] = True

    print("Shipment created successfully!")


def view_shipments(data):
    if not data["shipments"]:
        print("No shipments available")
        return

    for shipment in data["shipments"]:
        print(shipment)


def shipment_menu(data):
    while True:
        print("\n--- SHIPMENT MANAGEMENT ---")
        print("1. Create Shipment")
        print("2. View Shipments")
        print("3. Back")

        choice = input("Enter choice: ")

        if choice == "1":
            create_shipment(data)
        elif choice == "2":
            view_shipments(data)
        elif choice == "3":
            break
        else:
            print("Invalid choice")
