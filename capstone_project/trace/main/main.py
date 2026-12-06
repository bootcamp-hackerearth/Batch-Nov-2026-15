
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import select

from database import Base, engine, SessionLocal

# Import every model before creating the database tables
from items.items import Item
from lots.lot import Lot
from production.orders import ProductionOrder
from serials.serial import Serial
from trace.geneaology import GenealogyLink
from shipments.shipment import Shipment
from shipments.shipment_line import ShipmentLine

# Existing project operations
from lots.split import split_lot
from lots.merge import merge_lots
from production.consume import consume_lot
from production.complete import complete_production
from serials.check_digit import validate_serial
from trace.backward import backward_trace
from trace.forward import forward_trace
from trace.recall import recall_scope


# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# COMMON INPUT FUNCTIONS
# --------------------------------------------------

def get_text(message):
    while True:
        value = input(message).strip()

        if value:
            return value

        print("Please enter a value.")


def get_number(message):
    while True:
        try:
            return int(input(message).strip())
        except ValueError:
            print("Please enter a valid whole number.")


def get_quantity(message):
    while True:
        try:
            value = Decimal(input(message).strip())

            if not value.is_finite() or value <= 0:
                print("Quantity must be greater than zero.")
                continue

            return value

        except (InvalidOperation, ValueError):
            print("Please enter a valid quantity.")


def get_lot(session, lot_number):
    return session.execute(
        select(Lot).where(Lot.lot_number == lot_number)
    ).scalar_one_or_none()


def get_order(session, po_id):
    return session.get(ProductionOrder, po_id)


def get_item(session, item_id):
    return session.get(Item, item_id)


# --------------------------------------------------
# INVENTORY: ITEMS
# --------------------------------------------------

def add_item(session):
    print("\n--- Add Item ---")

    item_id = get_text("Enter item ID: ")
    item_name = get_text("Enter item name: ")
    description = input("Enter description (optional): ").strip()

    if get_item(session, item_id):
        print("Item ID already exists.")
        return

    item = Item(
        item_id=item_id,
        item_name=item_name,
        description=description or None
    )

    session.add(item)
    session.commit()

    print("Item added successfully.")


def list_items(session):
    print("\n--- Item List ---")

    items = session.scalars(
        select(Item).order_by(Item.item_id)
    ).all()

    if not items:
        print("No items found.")
        return

    for item in items:
        print(
            f"ID: {item.item_id} | "
            f"Name: {item.item_name} | "
            f"Description: {item.description or '-'}"
        )


# --------------------------------------------------
# INVENTORY: LOTS
# --------------------------------------------------

def add_lot(session):
    print("\n--- Add Lot ---")

    item_id = get_text("Enter existing item ID: ")
    item = get_item(session, item_id)

    if item is None:
        print("Item not found. Add the item first.")
        return

    lot_number = get_text("Enter lot number: ")

    if get_lot(session, lot_number):
        print("Lot number already exists.")
        return

    quantity = get_quantity("Enter quantity: ")
    unit = get_text("Enter unit (kg, pieces, etc.): ")

    supplier_id = input("Enter supplier ID (optional): ").strip()
    supplier_lot_no = input("Enter supplier lot number (optional): ").strip()

    lot = Lot(
        item_id=item_id,
        lot_number=lot_number,
        quantity=quantity,
        unit=unit,
        received_at=datetime.now(timezone.utc),
        supplier_id=supplier_id or None,
        supplier_lot_no=supplier_lot_no or None,
        status="available"
    )

    session.add(lot)
    session.commit()

    print("Lot added successfully.")


def list_lots(session):
    print("\n--- Lot List ---")

    lots = session.scalars(
        select(Lot).order_by(Lot.lot_number)
    ).all()

    if not lots:
        print("No lots found.")
        return

    for lot in lots:
        print(
            f"Lot: {lot.lot_number} | "
            f"Item: {lot.item_id} | "
            f"Quantity: {lot.quantity} {lot.unit} | "
            f"Status: {lot.status}"
        )


def split_existing_lot(session):
    print("\n--- Split Lot ---")

    lot_number = get_text("Enter parent lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Lot not found.")
        return

    print(f"Available quantity: {lot.quantity} {lot.unit}")

    count = get_number("How many child lots do you want? ")

    if count < 2:
        print("A split requires at least two child lots.")
        return

    quantities = []

    for index in range(count):
        quantity = get_quantity(
            f"Enter quantity for child lot {index + 1}: "
        )
        quantities.append(quantity)

    children = split_lot(
        session,
        lot.lot_id,
        quantities
    )

    session.commit()

    print("Lot split successfully.")

    for child in children:
        print(
            f"Created lot: {child.lot_number} "
            f"with quantity {child.quantity} {child.unit}"
        )


def merge_existing_lots(session):
    print("\n--- Merge Lots ---")

    lot_numbers = get_text(
        "Enter lot numbers separated by commas: "
    )

    numbers = [
        number.strip()
        for number in lot_numbers.split(",")
        if number.strip()
    ]

    if len(numbers) < 2:
        print("Enter at least two lot numbers.")
        return

    lots = []

    for number in numbers:
        lot = get_lot(session, number)

        if lot is None:
            print(f"Lot {number} was not found.")
            return

        lots.append(lot)

    merged_number = get_text("Enter new merged lot number: ")

    if get_lot(session, merged_number):
        print("That lot number already exists.")
        return

    merged = merge_lots(
        session,
        [lot.lot_id for lot in lots],
        merged_number
    )

    session.commit()

    print(
        f"Lots merged successfully into {merged.lot_number}. "
        f"Combined quantity: {merged.quantity} {merged.unit}"
    )


# --------------------------------------------------
# INVENTORY: HOLD AND RELEASE
# --------------------------------------------------

def hold_lot(session):
    print("\n--- Place Lot on Hold ---")

    lot_number = get_text("Enter lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Lot not found.")
        return

    if lot.status not in ("available", "released"):
        print(f"Cannot hold a lot with status '{lot.status}'.")
        return

    lot.status = "hold"
    session.commit()

    print("Lot placed on hold successfully.")


def release_lot(session):
    print("\n--- Release Lot ---")

    lot_number = get_text("Enter lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Lot not found.")
        return

    if lot.status != "hold":
        print("This lot is not currently on hold.")
        return

    lot.status = "released"
    session.commit()

    print("Lot released successfully.")


# --------------------------------------------------
# PRODUCTION
# --------------------------------------------------

def create_production_order(session):
    print("\n--- Create Production Order ---")

    item_id = get_text("Enter finished item ID: ")
    item = get_item(session, item_id)

    if item is None:
        print("Item not found. Add the item first.")
        return

    planned_quantity = get_quantity("Enter planned quantity: ")

    order = ProductionOrder(
        item_id=item_id,
        qty_planned=planned_quantity,
        qty_good=Decimal("0"),
        started_at=datetime.now(timezone.utc),
        finished_at=None
    )

    session.add(order)
    session.commit()

    print("Production order created successfully.")
    print(f"Production Order ID: {order.po_id}")


def list_production_orders(session):
    print("\n--- Production Orders ---")

    orders = session.scalars(
        select(ProductionOrder).order_by(ProductionOrder.po_id)
    ).all()

    if not orders:
        print("No production orders found.")
        return

    for order in orders:
        status = (
            "Completed"
            if order.finished_at is not None
            else "In Progress"
        )

        print(
            f"PO ID: {order.po_id} | "
            f"Item: {order.item_id} | "
            f"Planned: {order.qty_planned} | "
            f"Good: {order.qty_good} | "
            f"Status: {status}"
        )


def consume_material(session):
    print("\n--- Consume Material ---")

    po_id = get_number("Enter production order ID: ")
    order = get_order(session, po_id)

    if order is None:
        print("Production order not found.")
        return

    if order.finished_at is not None:
        print("This production order is already completed.")
        return

    lot_number = get_text("Enter component lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Component lot not found.")
        return

    quantity = get_quantity("Enter quantity to consume: ")
    operation_seq = get_number("Enter operation sequence number: ")

    consume_lot(
        session,
        production_order=po_id,
        operation_seq=operation_seq,
        lot_id=lot.lot_id,
        qty_used=quantity
    )

    session.commit()

    print("Material consumption recorded successfully.")


def complete_order(session):
    print("\n--- Complete Production Order ---")

    po_id = get_number("Enter production order ID: ")
    order = get_order(session, po_id)

    if order is None:
        print("Production order not found.")
        return

    if order.finished_at is not None:
        print("This order is already completed.")
        return

    print(f"Finished item: {order.item_id}")
    print(f"Planned quantity: {order.qty_planned}")

    finished_lot_number = get_text("Enter finished lot number: ")
    quantity_good = get_quantity("Enter good production quantity: ")
    unit = get_text("Enter unit: ")

    finished_lot = complete_production(
        session,
        production_order=po_id,
        finished_lot_number=finished_lot_number,
        finished_item_id=order.item_id,
        quantity_good=quantity_good,
        unit=unit
    )

    session.commit()

    print("Production completed successfully.")
    print(f"Finished lot number: {finished_lot.lot_number}")


def register_serial(session):
    print("\n--- Register Serial Number ---")

    serial_no = get_text("Enter serial number: ")

    if not validate_serial(serial_no):
        print("Invalid serial number or check digit.")
        return

    if session.get(Serial, serial_no):
        print("This serial number is already registered.")
        return

    po_id = get_number("Enter production order ID: ")
    order = get_order(session, po_id)

    if order is None:
        print("Production order not found.")
        return

    serial = Serial(
        serial_no=serial_no,
        item_id=order.item_id,
        po_id=order.po_id,
        produced_at=datetime.now(timezone.utc),
        status="produced"
    )

    session.add(serial)
    session.flush()

    link = GenealogyLink(
        link_type="serial",
        parent_lot_id=None,
        child_lot_id=None,
        po_id=order.po_id,
        operation_seq=None,
        serial_no=serial_no,
        qty=None,
        created_at=datetime.now(timezone.utc)
    )

    session.add(link)
    session.commit()

    print("Serial number registered successfully.")


# --------------------------------------------------
# SHIPMENTS
# --------------------------------------------------

def create_shipment(session):
    print("\n--- Create Shipment ---")

    customer_id = get_number("Enter customer ID: ")

    shipment = Shipment(
        customer_id=customer_id,
        ship_date=datetime.now(timezone.utc)
    )

    session.add(shipment)
    session.flush()

    print("\nWhat do you want to ship?")
    print("1. A lot")
    print("2. A serial number")

    choice = input("Enter choice: ").strip()

    if choice == "1":
        lot_number = get_text("Enter lot number: ")
        lot = get_lot(session, lot_number)

        if lot is None:
            print("Lot not found.")
            return

        if lot.status not in ("available", "released"):
            print("This lot is not available for shipment.")
            return

        quantity = get_quantity("Enter shipment quantity: ")

        if quantity > Decimal(str(lot.quantity)):
            print("Shipment quantity exceeds available quantity.")
            return

        line = ShipmentLine(
            ship_id=shipment.ship_id,
            serial_no=None,
            lot_id=lot.lot_id,
            qty=quantity
        )

        lot.quantity = Decimal(str(lot.quantity)) - quantity

        if lot.quantity == 0:
            lot.status = "shipped"

    elif choice == "2":
        serial_no = get_text("Enter serial number: ")
        serial = session.get(Serial, serial_no)

        if serial is None:
            print("Serial number not found.")
            return

        if serial.status == "shipped":
            print("This serial number has already been shipped.")
            return

        line = ShipmentLine(
            ship_id=shipment.ship_id,
            serial_no=serial_no,
            lot_id=None,
            qty=Decimal("1")
        )

        serial.status = "shipped"

    else:
        print("Invalid choice.")
        return

    session.add(line)
    session.commit()

    print("Shipment created successfully.")
    print(f"Shipment ID: {shipment.ship_id}")


def list_shipments(session):
    print("\n--- Shipments ---")

    shipments = session.scalars(
        select(Shipment).order_by(Shipment.ship_id)
    ).all()

    if not shipments:
        print("No shipments found.")
        return

    for shipment in shipments:
        print(
            f"Shipment ID: {shipment.ship_id} | "
            f"Customer ID: {shipment.customer_id} | "
            f"Date: {shipment.ship_date}"
        )

        lines = session.scalars(
            select(ShipmentLine).where(
                ShipmentLine.ship_id == shipment.ship_id
            )
        ).all()

        for line in lines:
            if line.serial_no:
                print(f"  Serial: {line.serial_no}")
            else:
                print(
                    f"  Lot ID: {line.lot_id} | "
                    f"Quantity: {line.qty}"
                )


# --------------------------------------------------
# TRACEABILITY
# --------------------------------------------------

def backward_trace_menu(session):
    print("\n--- Backward Trace ---")

    print("1. Trace from a lot")
    print("2. Trace from a serial number")

    choice = input("Enter choice: ").strip()

    if choice == "1":
        lot_number = get_text("Enter lot number: ")
        lot = get_lot(session, lot_number)

        if lot is None:
            print("Lot not found.")
            return

        result = backward_trace(
            "lot",
            lot.lot_id,
            session.scalars(select(GenealogyLink)).all(),
            session.scalars(select(Serial)).all()
        )

    elif choice == "2":
        serial_no = get_text("Enter serial number: ")

        if session.get(Serial, serial_no) is None:
            print("Serial number not found.")
            return

        result = backward_trace(
            "serial",
            serial_no,
            session.scalars(select(GenealogyLink)).all(),
            session.scalars(select(Serial)).all()
        )

    else:
        print("Invalid choice.")
        return

    print("\nBackward Trace Result")
    print("---------------------")

    print("Component lot IDs:")

    for lot_id in result["lot_ids"]:
        lot = session.get(Lot, lot_id)
        print(f"  {lot.lot_number if lot else lot_id}")

    print("Production order IDs:")

    for po_id in result["production_order_ids"]:
        print(f"  {po_id}")

    if not result["lot_ids"] and not result["production_order_ids"]:
        print("No related genealogy records were found.")


def forward_trace_menu(session):
    print("\n--- Forward Trace ---")

    lot_number = get_text("Enter starting lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Lot not found.")
        return

    result = forward_trace(
        start_lot_id=lot.lot_id,
        genealogy_links=session.scalars(
            select(GenealogyLink)
        ).all(),
        shipment_lines=session.scalars(
            select(ShipmentLine)
        ).all(),
        serials=session.scalars(
            select(Serial)
        ).all(),
        max_depth=20
    )

    print("\nForward Trace Result")
    print("--------------------")

    print("Affected lots:")

    for lot_id in result["lot_ids"]:
        affected_lot = session.get(Lot, lot_id)
        print(
            f"  {affected_lot.lot_number if affected_lot else lot_id}"
        )

    print("Affected serials:")

    for serial_no in result["serial_nos"]:
        print(f"  {serial_no}")

    print("Production orders:")

    for po_id in result["production_order_ids"]:
        print(f"  {po_id}")

    print("Shipment IDs:")

    for ship_id in result["shipment_ids"]:
        print(f"  {ship_id}")

    if (
        len(result["lot_ids"]) == 1
        and not result["serial_nos"]
        and not result["production_order_ids"]
        and not result["shipment_ids"]
    ):
        print("No downstream genealogy records were found.")


def recall_report(session):
    print("\n--- Recall Report ---")

    lot_number = get_text("Enter affected lot number: ")
    lot = get_lot(session, lot_number)

    if lot is None:
        print("Lot not found.")
        return

    result = recall_scope(
        start_lot_id=lot.lot_id,
        genealogy_links=session.scalars(
            select(GenealogyLink)
        ).all(),
        shipment_lines=session.scalars(
            select(ShipmentLine)
        ).all(),
        lots=session.scalars(
            select(Lot)
        ).all(),
        serials=session.scalars(
            select(Serial)
        ).all(),
        shipments=session.scalars(
            select(Shipment)
        ).all()
    )

    print("\nRecall Report")
    print("-------------")

    print("Affected serials:")

    for serial_no in result["serials"]:
        print(f"  {serial_no}")

    print("Affected shipments:")

    for ship_id in result["shipments"]:
        print(f"  {ship_id}")

    print("Affected customers:")

    for customer_id in result["customer_ids"]:
        print(f"  {customer_id}")

    print(f"Quantity remaining in stock: {result['in_stock_qty']}")


# --------------------------------------------------
# MENU DISPLAY
# --------------------------------------------------

def inventory_menu(session):
    while True:
        print("\n========== INVENTORY ==========")
        print("1. Add Item")
        print("2. View Items")
        print("3. Add Lot")
        print("4. View Lots")
        print("5. Split Lot")
        print("6. Merge Lots")
        print("7. Place Lot on Hold")
        print("8. Release Lot")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_item(session)
        elif choice == "2":
            list_items(session)
        elif choice == "3":
            add_lot(session)
        elif choice == "4":
            list_lots(session)
        elif choice == "5":
            split_existing_lot(session)
        elif choice == "6":
            merge_existing_lots(session)
        elif choice == "7":
            hold_lot(session)
        elif choice == "8":
            release_lot(session)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def production_menu(session):
    while True:
        print("\n========== PRODUCTION ==========")
        print("1. Create Production Order")
        print("2. View Production Orders")
        print("3. Consume Material")
        print("4. Complete Production")
        print("5. Register Serial Number")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_production_order(session)
        elif choice == "2":
            list_production_orders(session)
        elif choice == "3":
            consume_material(session)
        elif choice == "4":
            complete_order(session)
        elif choice == "5":
            register_serial(session)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def shipment_menu(session):
    while True:
        print("\n========== SHIPMENTS ==========")
        print("1. Create Shipment")
        print("2. View Shipments")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_shipment(session)
        elif choice == "2":
            list_shipments(session)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def traceability_menu(session):
    while True:
        print("\n========== TRACEABILITY ==========")
        print("1. Backward Trace")
        print("2. Forward Trace")
        print("3. Recall Report")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            backward_trace_menu(session)
        elif choice == "2":
            forward_trace_menu(session)
        elif choice == "3":
            recall_report(session)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():
    print("\n======================================")
    print("   MANUFACTURING TRACEABILITY SYSTEM")
    print("======================================")

    with SessionLocal() as session:

        while True:
            print("\n============== MAIN MENU ==============")
            print("1. Inventory")
            print("2. Production")
            print("3. Shipments")
            print("4. Traceability")
            print("0. Exit")

            choice = input("Enter your choice: ").strip()

            try:
                if choice == "1":
                    inventory_menu(session)

                elif choice == "2":
                    production_menu(session)

                elif choice == "3":
                    shipment_menu(session)

                elif choice == "4":
                    traceability_menu(session)

                elif choice == "0":
                    print("\nThank you for using the system.")
                    break

                else:
                    print("Invalid choice. Please try again.")

            except Exception as error:
                session.rollback()
                print(f"\nOperation failed: {error}")
                print("No changes from that operation were saved.")


if __name__ == "__main__":
    main()
