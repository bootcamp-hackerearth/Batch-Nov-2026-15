from datetime import datetime, timezone
from models import Shipment

# DISPLAYING IN TABLE

def display_table(headers, rows):
    if not rows:
        print("No records found.")
        return

    widths = []

    for index, header in enumerate(headers):
        max_width = max(
            len(str(row[index])) for row in rows
        )
        widths.append(max(len(header), max_width))

    border = "+" + "+".join(
        "-" * (width + 2) for width in widths
    ) + "+"

    print(border)

    print(
        "| " + " | ".join(
            header.ljust(widths[index])
            for index, header in enumerate(headers)
        ) + " |"
    )

    print(border)

    for row in rows:
        print(
            "| " + " | ".join(
                str(value).ljust(widths[index])
                for index, value in enumerate(row)
            ) + " |"
        )

    print(border)


# VALIDATION FUNCTIONS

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
            (item for item in data.get("lots", [])
             if item.get("lot_id") == lot_id),
            None
        )

        if lot and lot.get("status", "Available") == "Hold":
            return True

    return False


def shipment_id_exists(data, shipment_id):
    return any(
        item.get("shipment_id") == shipment_id
        for item in data.get("shipments", [])
    )


# CREATE SINGLE SHIPMENT

def create_shipment(data):
    shipment_id = input("Enter Shipment ID: ").strip()

    if not shipment_id:
        print("\nShipment ID cannot be empty!")
        return

    if shipment_id_exists(data, shipment_id):
        print("\nShipment ID already exists!")
        return

    serial_no = input("Enter Serial Number: ").strip()

    serial = next(
        (item for item in data.get("serials", [])
         if item.get("serial_no") == serial_no),
        None
    )

    if serial is None:
        print("\nSerial not found!")
        return

    if serial.get("shipped", False):
        print("\nSerial already shipped!")
        return

    if is_linked_to_held_lot(data, serial):
        print(
            "\nShipment rejected:",
            "Product is linked to a HOLD lot!"
        )
        return

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("\nCustomer ID cannot be empty!")
        return

    shipment = Shipment(shipment_id, serial_no)

    shipment_date = datetime.now(timezone.utc).isoformat()

    shipment_record = {
        "shipment_id": shipment.shipment_id,
        "serial_no": shipment.serial_no,
        "customer_id": customer_id,
        "ship_date": shipment_date,
        "shipment_date": shipment_date
    }

    lot_ids = get_serial_lot_ids(serial)

    if len(lot_ids) == 1:
        shipment_record["lot_id"] = next(iter(lot_ids))

    data.setdefault("shipments", []).append(shipment_record)

    serial["shipped"] = True

    print("\n" + "=" * 80)
    print("                    SHIPMENT CREATED SUCCESSFULLY")
    print("=" * 80)

    display_table(
        ["FIELD", "DETAILS"],
        [
            ["Shipment ID", shipment_id],
            ["Serial Number", serial_no],
            ["Customer ID", customer_id],
            ["Shipment Date", shipment_date],
            ["Status", "Shipped"]
        ]
    )

    print("=" * 80)


# CREATING BULK LOT SHIPMENT

def create_bulk_lot_shipment(data):
    shipment_id = input("Enter Shipment ID: ").strip()

    if not shipment_id:
        print("\nShipment ID cannot be empty!")
        return

    if shipment_id_exists(data, shipment_id):
        print("\nShipment ID already exists!")
        return

    lot_id = input("Enter Lot ID: ").strip()

    lot = next(
        (item for item in data.get("lots", [])
         if item.get("lot_id") == lot_id),
        None
    )

    if lot is None:
        print("\nLot not found!")
        return

    if lot.get("status", "Available") == "Hold":
        print("\nBulk shipment rejected: Lot is on HOLD!")
        return

    if lot.get("status", "Available") == "Consumed":
        print("\nBulk shipment rejected: Lot is consumed!")
        return

    try:
        quantity = int(
            input("Enter Shipment Quantity: ").strip()
        )

        if quantity <= 0:
            print("\nQuantity must be positive!")
            return

    except ValueError:
        print("\nInvalid quantity!")
        return

    # Find eligible serials linked to this lot.
    
    eligible_serials = []

    for serial in data.get("serials", []):

        if lot_id not in get_serial_lot_ids(serial):
            continue

        if serial.get("shipped", False):
            continue

        if is_linked_to_held_lot(data, serial):
            continue

        eligible_serials.append(serial)

    if quantity > len(eligible_serials):
        print(
            "\nInsufficient eligible serials!",
            "Available:", len(eligible_serials)
        )
        return

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id:
        print("\nCustomer ID cannot be empty!")
        return

    selected_serials = eligible_serials[:quantity]

    shipment_date = datetime.now(timezone.utc).isoformat()

    shipment_rows = []

    for serial in selected_serials:

        data.setdefault("shipments", []).append({
            "shipment_id": shipment_id,
            "serial_no": serial["serial_no"],
            "lot_id": lot_id,
            "customer_id": customer_id,
            "ship_date": shipment_date,
            "shipment_date": shipment_date
        })

        serial["shipped"] = True

        shipment_rows.append([
            serial["serial_no"],
            lot_id,
            customer_id,
            "Shipped"
        ])

    print("\n" + "=" * 100)
    print("                  BULK SHIPMENT CREATED SUCCESSFULLY")
    print("=" * 100)

    print("Shipment ID  :", shipment_id)
    print("Shipment Date:", shipment_date)

    print("\nSHIPPED SERIALS")

    display_table(
        ["SERIAL NUMBER", "LOT ID", "CUSTOMER ID", "STATUS"],
        shipment_rows
    )

    print("\n" + "=" * 100)
    print("Total Serials Shipped:", len(selected_serials))
    print("=" * 100)


# VIEW SHIPMENT

def view_shipments(data):
    shipments = data.get("shipments", [])

    if not shipments:
        print("\nNo shipments available.")
        return

    print("\n" + "=" * 120)
    print("                         SHIPMENT RECORDS")
    print("=" * 120)

    rows = []

    for index, shipment in enumerate(shipments, start=1):
        rows.append([
            index,
            shipment.get("shipment_id", "N/A"),
            shipment.get("serial_no", "N/A"),
            shipment.get("lot_id", "N/A"),
            shipment.get("customer_id", "N/A"),
            shipment.get(
                "ship_date",
                shipment.get("shipment_date", "N/A")
            )
        ])

    display_table(
        [
            "NO.",
            "SHIPMENT ID",
            "SERIAL NUMBER",
            "LOT ID",
            "CUSTOMER ID",
            "SHIPMENT DATE"
        ],
        rows
    )

# SHIPMENT SUMMARY
    
    unique_shipments = set(
        shipment.get("shipment_id")
        for shipment in shipments
    )

    unique_customers = set(
        shipment.get("customer_id")
        for shipment in shipments
        if shipment.get("customer_id")
    )

    print("\nSHIPMENT SUMMARY")

    display_table(
        ["DESCRIPTION", "COUNT"],
        [
            ["Total Shipment Records", len(shipments)],
            ["Unique Shipment IDs", len(unique_shipments)],
            ["Unique Customers", len(unique_customers)]
        ]
    )

    print("=" * 120)


# SHIPMENT MENU

def shipment_menu(data):
    while True:
        print("\n" + "=" * 45)
        print("              SHIPMENT MANAGEMENT")
        print("=" * 45)

        print("1. Create Single Shipment")
        print("2. Bulk Lot Shipment")
        print("3. View Shipments")
        print("4. Back")

        print("=" * 45)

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
            print("\nInvalid choice! Please try again.")
