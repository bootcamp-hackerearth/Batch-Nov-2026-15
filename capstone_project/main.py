
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select

# Database
from database import Base, engine, SessionLocal

# Models
from lots.lot import Lot
from production.orders import ProductionOrder
from serials.serial import Serial
from trace.geneaology import GenealogyLink
from shipments.shipment import Shipment
from shipments.shipment_line import ShipmentLine

# Operations
from lots.split import split_lot
from lots.merge import merge_lots
from production.consume import consume_lot
from production.complete import complete_production
from serials.check_digit import validate_serial
from trace.backward import backward_trace
from trace.forward import forward_trace
from trace.recall import recall_scope


# Import all models before creating tables.
Base.metadata.create_all(bind=engine)


def get_input(prompt):
    return input(prompt).strip()


def get_number(prompt):
    return int(get_input(prompt))


def get_decimal(prompt):
    return Decimal(get_input(prompt))


def get_lot(session, lot_number):
    return session.execute(
        select(Lot).where(Lot.lot_number == lot_number)
    ).scalar_one_or_none()


def add_lot():
    with SessionLocal() as session:
        try:
            item_id = get_input("Item ID: ")
            lot_number = get_input("Lot number: ")
            quantity = get_decimal("Quantity: ")
            unit = get_input("Unit (kg, pcs, etc.): ")
            supplier_id = get_input("Supplier ID (optional): ")
            supplier_lot = get_input("Supplier lot number (optional): ")

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")

            if get_lot(session, lot_number):
                raise ValueError("That lot number already exists.")

            lot = Lot(
                item_id=item_id,
                lot_number=lot_number,
                quantity=quantity,
                unit=unit,
                received_at=datetime.now(timezone.utc),
                supplier_id=supplier_id or None,
                supplier_lot_no=supplier_lot or None,
                status="available"
            )

            session.add(lot)
            session.commit()

            print(f"\nLot created. ID: {lot.lot_id}")

        except Exception as error:
            session.rollback()
            print("Error:", error)


def list_lots():
    with SessionLocal() as session:
        lots = session.scalars(select(Lot)).all()

        print("\n--- LOT INVENTORY ---")
        if not lots:
            print("No lots found.")
            return

        for lot in lots:
            print(
                f"Lot: {lot.lot_number} | "
                f"ID: {lot.lot_id} | "
                f"Item: {lot.item_id} | "
                f"Quantity: {lot.quantity} {lot.unit} | "
                f"Status: {lot.status}"
            )


def create_production_order():
    with SessionLocal() as session:
        try:
            item_id = get_number("Finished item ID (number): ")
            planned = get_decimal("Planned quantity: ")

            if planned <= 0:
                raise ValueError("Planned quantity must be positive.")

            order = ProductionOrder(
                item_id=item_id,
                qty_planned=planned,
                qty_good=Decimal("0"),
                started_at=datetime.now(timezone.utc)
            )

            session.add(order)
            session.commit()

            print("Production order created. PO ID:", order.po_id)

        except Exception as error:
            session.rollback()
            print("Error:", error)


def consume_material():
    with SessionLocal() as session:
        try:
            po_id = get_number("Production order ID: ")
            operation_seq = get_number("Operation sequence: ")
            lot_number = get_input("Component lot number: ")
            quantity = get_decimal("Quantity to consume: ")

            lot = get_lot(session, lot_number)
            if lot is None:
                raise LookupError("Lot not found.")

            consume_lot(
                session=session,
                production_order=po_id,
                operation_seq=operation_seq,
                lot_id=lot.lot_id,
                qty_used=quantity
            )

            session.commit()
            print("Material consumption recorded.")

        except Exception as error:
            session.rollback()
            print("Error:", error)


def complete_order():
    with SessionLocal() as session:
        try:
            po_id = get_number("Production order ID: ")
            lot_number = get_input("Finished lot number: ")
            item_id = get_input("Finished item ID: ")
            quantity = get_decimal("Good quantity: ")
            unit = get_input("Unit: ")

            lot = complete_production(
                session=session,
                production_order=po_id,
                finished_lot_number=lot_number,
                finished_item_id=item_id,
                quantity_good=quantity,
                unit=unit
            )

            session.commit()
            print("Production completed.")
            print("Finished lot ID:", lot.lot_id)

        except Exception as error:
            session.rollback()
            print("Error:", error)


def register_serial():
    with SessionLocal() as session:
        try:
            serial_no = get_input("Enter complete serial number: ")

            if not validate_serial(serial_no):
                raise ValueError("Invalid serial number or check digit.")

            if session.get(Serial, serial_no):
                raise ValueError("Serial number already exists.")

            po_id = get_number("Production order ID: ")
            order = session.get(ProductionOrder, po_id)

            if order is None:
                raise LookupError("Production order not found.")

            serial = Serial(
                serial_no=serial_no,
                item_id=order.item_id,
                po_id=po_id,
                produced_at=datetime.now(timezone.utc),
                status="produced"
            )

            session.add(serial)

            # Link the serial to its production order.
            session.add(
                GenealogyLink(
                    link_type="serial",
                    parent_lot_id=None,
                    child_lot_id=None,
                    po_id=po_id,
                    operation_seq=None,
                    serial_no=serial_no,
                    qty=Decimal("1"),
                    created_at=datetime.now(timezone.utc)
                )
            )

            session.commit()
            print("Serial registered successfully.")

        except Exception as error:
            session.rollback()
            print("Error:", error)


def split_a_lot():
    with SessionLocal() as session:
        try:
            lot_number = get_input("Parent lot number: ")
            lot = get_lot(session, lot_number)

            if lot is None:
                raise LookupError("Lot not found.")

            print("Enter child quantities separated by commas.")
            print("Example: 30, 20, 50")
            quantities = [
                value.strip()
                for value in get_input("Quantities: ").split(",")
            ]

            children = split_lot(
                session,
                lot.lot_id,
                quantities
            )

            session.commit()

            print("Lot split successfully.")
            for child in children:
                print(child.lot_number, child.quantity, child.lot_id)

        except Exception as error:
            session.rollback()
            print("Error:", error)


def merge_two_or_more_lots():
    with SessionLocal() as session:
        try:
            print("Enter lot numbers separated by commas.")
            numbers = [
                value.strip()
                for value in get_input("Lot numbers: ").split(",")
            ]

            lots = [get_lot(session, number) for number in numbers]

            if any(lot is None for lot in lots):
                raise LookupError("One or more lots were not found.")

            merged_number = get_input("New merged lot number: ")

            merged = merge_lots(
                session,
                [lot.lot_id for lot in lots],
                merged_number
            )

            session.commit()
            print("Lots merged successfully.")
            print("New lot:", merged.lot_number)
            print("Quantity:", merged.quantity)

        except Exception as error:
            session.rollback()
            print("Error:", error)


def change_lot_status():
    with SessionLocal() as session:
        try:
            lot_number = get_input("Lot number: ")
            lot = get_lot(session, lot_number)

            if lot is None:
                raise LookupError("Lot not found.")

            print("1. Place lot on hold")
            print("2. Release lot")
            choice = get_input("Choose: ")

            if choice == "1":
                if lot.status not in ("available", "released"):
                    raise ValueError("Only available lots can be held.")
                lot.status = "hold"
                print("Lot placed on hold.")

            elif choice == "2":
                if lot.status != "hold":
                    raise ValueError("This lot is not on hold.")
                lot.status = "released"
                print("Lot released.")

            else:
                print("Invalid choice.")
                return

            session.commit()

        except Exception as error:
            session.rollback()
            print("Error:", error)


def create_shipment():
    with SessionLocal() as session:
        try:
            customer_id = get_number("Customer ID: ")

            print("Ship either a lot or a serial.")
            print("1. Lot")
            print("2. Serial")
            choice = get_input("Choose: ")

            shipment = Shipment(
                customer_id=customer_id,
                ship_date=datetime.now(timezone.utc)
            )

            session.add(shipment)
            session.flush()

            if choice == "1":
                lot_number = get_input("Lot number: ")
                lot = get_lot(session, lot_number)

                if lot is None:
                    raise LookupError("Lot not found.")

                if lot.status == "hold":
                    raise PermissionError("Cannot ship a lot on hold.")

                if lot.status not in ("available", "released"):
                    raise ValueError("Lot is not available for shipping.")

                quantity = get_decimal("Quantity to ship: ")

                if quantity <= 0 or quantity > Decimal(str(lot.quantity)):
                    raise ValueError("Invalid shipment quantity.")

                lot.quantity = Decimal(str(lot.quantity)) - quantity

                if lot.quantity == 0:
                    lot.status = "shipped"

                line = ShipmentLine(
                    ship_id=shipment.ship_id,
                    lot_id=lot.lot_id,
                    serial_no=None,
                    qty=quantity
                )

            elif choice == "2":
                serial_no = get_input("Serial number: ")
                serial = session.get(Serial, serial_no)

                if serial is None:
                    raise LookupError("Serial not found.")

                if serial.status != "produced":
                    raise ValueError("Serial is not available for shipping.")

                serial.status = "shipped"

                line = ShipmentLine(
                    ship_id=shipment.ship_id,
                    lot_id=None,
                    serial_no=serial_no,
                    qty=Decimal("1")
                )

            else:
                raise ValueError("Invalid choice.")

            session.add(line)
            session.commit()

            print("Shipment created. Shipment ID:", shipment.ship_id)

        except Exception as error:
            session.rollback()
            print("Error:", error)


def backward_trace_menu():
    with SessionLocal() as session:
        try:
            print("1. Trace from serial")
            print("2. Trace from lot")
            choice = get_input("Choose: ")

            if choice == "1":
                serial_no = get_input("Serial number: ")
                node_type = "serial"
                node_id = serial_no

            elif choice == "2":
                lot_number = get_input("Lot number: ")
                lot = get_lot(session, lot_number)

                if lot is None:
                    raise LookupError("Lot not found.")

                node_type = "lot"
                node_id = lot.lot_id

            else:
                print("Invalid choice.")
                return

            links = session.scalars(select(GenealogyLink)).all()
            serials = session.scalars(select(Serial)).all()

            result = backward_trace(
                node_type,
                node_id,
                links,
                serials
            )

            print("\nComponent lot IDs:")
            for lot_id in result["lot_ids"]:
                lot = session.get(Lot, lot_id)
                print(lot.lot_number if lot else lot_id)

            print("\nProduction order IDs:")
            print(result["production_order_ids"])

        except Exception as error:
            print("Error:", error)


def forward_trace_menu():
    with SessionLocal() as session:
        try:
            lot_number = get_input("Starting lot number: ")
            lot = get_lot(session, lot_number)

            if lot is None:
                raise LookupError("Lot not found.")

            links = session.scalars(select(GenealogyLink)).all()
            lines = session.scalars(select(ShipmentLine)).all()
            serials = session.scalars(select(Serial)).all()

            result = forward_trace(
                lot.lot_id,
                links,
                lines,
                serials,
                max_depth=1000000
            )

            print("\nAffected lots:")
            for lot_id in result["lot_ids"]:
                found = session.get(Lot, lot_id)
                print(found.lot_number if found else lot_id)

            print("\nAffected serials:")
            print(result["serial_nos"])

            print("\nProduction orders:")
            print(result["production_order_ids"])

            print("\nShipment IDs:")
            print(result["shipment_ids"])

        except Exception as error:
            print("Error:", error)


def recall_report():
    with SessionLocal() as session:
        try:
            lot_number = get_input("Lot number to recall: ")
            lot = get_lot(session, lot_number)

            if lot is None:
                raise LookupError("Lot not found.")

            links = session.scalars(select(GenealogyLink)).all()
            lines = session.scalars(select(ShipmentLine)).all()
            lots = session.scalars(select(Lot)).all()
            serials = session.scalars(select(Serial)).all()
            shipments = session.scalars(select(Shipment)).all()

            result = recall_scope(
                lot.lot_id,
                links,
                lines,
                lots,
                serials,
                shipments
            )

            print("\n--- RECALL REPORT ---")
            print("Lot:", lot.lot_number)
            print("Affected serials:", result["serials"])
            print("Affected shipment IDs:", result["shipments"])
            print("Affected customer IDs:", result["customer_ids"])
            print("Quantity in stock:", result["in_stock_qty"])

        except Exception as error:
            print("Error:", error)


def show_menu():
    print("\n========== TRACEABILITY SYSTEM ==========")
    print("1.  Add a new lot")
    print("2.  View all lots")
    print("3.  Create production order")
    print("4.  Consume material")
    print("5.  Complete production")
    print("6.  Register serial number")
    print("7.  Split a lot")
    print("8.  Merge lots")
    print("9.  Hold / release a lot")
    print("10. Create shipment")
    print("11. Backward trace")
    print("12. Forward trace")
    print("13. Generate recall report")
    print("0.  Exit")
    print("=========================================")


def main():
    actions = {
        "1": add_lot,
        "2": list_lots,
        "3": create_production_order,
        "4": consume_material,
        "5": complete_order,
        "6": register_serial,
        "7": split_a_lot,
        "8": merge_two_or_more_lots,
        "9": change_lot_status,
        "10": create_shipment,
        "11": backward_trace_menu,
        "12": forward_trace_menu,
        "13": recall_report
    }

    while True:
        show_menu()
        choice = get_input("Enter your choice: ")

        if choice == "0":
            print("Thank you. Exiting the application.")
            break

        action = actions.get(choice)

        if action:
            action()
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
