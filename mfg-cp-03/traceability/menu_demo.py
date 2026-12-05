
"""Menu-Driven Manufacturing Traceability System - Sprint 1 Demo."""

from datetime import date
from decimal import Decimal

from .store import TraceabilityStore
from .lots.lot import create_lot
from .lots.split import split_lot
from .lots.merge import merge_lots
from .production.orders import create_production_order
from .production.consume import consume_lot
from .serials.serial import build_serial, register_serial
from .shipments.ship import create_shipment
from .holds.hold import place_hold, release_hold
from .trace.backward import trace_backward
from .trace.forward import trace_forward
from .trace.recall import recall_scope


# --------------------------------------------------
# COMMON FUNCTIONS
# --------------------------------------------------

def heading(title):
    print("\n" + "=" * 55)
    print(title.center(55))
    print("=" * 55)


def pause():
    input("\nPress Enter to continue...")


def find_lot(store, lot_number):
    lots = store.lots_by_number(lot_number)
    if not lots:
        raise ValueError(f"Lot {lot_number!r} was not found.")
    if len(lots) > 1:
        raise ValueError("Multiple lots found. Please use a unique lot number.")
    return lots[0]


# --------------------------------------------------
# SAMPLE DATA
# --------------------------------------------------

def setup_demo():
    store = TraceabilityStore()

    steel = create_lot(
        store,
        item_id="STEEL",
        lot_number="STEEL-100",
        quantity=100,
        unit="kg",
        supplier_id="SUPPLIER-A"
    )

    create_production_order(
        store,
        po_id="PO-100",
        item_id="PUMP",
        qty_planned=2
    )

    consume_lot(
        store,
        "PO-100",
        steel.lot_id,
        1,
        20
    )

    serials = []

    for i in range(1, 3):
        serial = build_serial("PUMP", date.today(), i)

        result = register_serial(
            store,
            serial,
            "PUMP",
            "PO-100"
        )

        serials.append(result.serial_no)

    create_shipment(
        store,
        "SHIP-100",
        "CUSTOMER-A",
        [{"serial_no": serials[0]}],
        date.today()
    )

    return store, steel, serials


# --------------------------------------------------
# F-01: LOT MASTER
# --------------------------------------------------

def lot_master_menu(store):
    heading("F-01 - LOT MASTER")

    print("1. Create New Lot")
    print("2. View Existing Lots")

    choice = input("\nEnter choice: ").strip()

    try:
        if choice == "1":
            item_id = input("Item ID: ").strip()
            lot_number = input("Lot Number: ").strip()
            quantity = input("Quantity: ").strip()
            unit = input("Unit: ").strip()
            supplier_id = input("Supplier ID: ").strip()

            lot = create_lot(
                store,
                item_id=item_id,
                lot_number=lot_number,
                quantity=quantity,
                unit=unit,
                supplier_id=supplier_id
            )

            print("\nLot created successfully!")
            print("Lot ID:", lot.lot_id)
            print("Lot Number:", lot.lot_number)
            print("Quantity:", lot.quantity, lot.unit)
            print("Status:", lot.status.value)

        elif choice == "2":
            heading("REGISTERED LOTS")

            for lot in store.lots.values():
                print(
                    lot.lot_number,
                    "| Item:", lot.item_id,
                    "| Quantity:", lot.quantity, lot.unit,
                    "| Status:", lot.status.value
                )

        else:
            print("Invalid choice.")

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-02: SERIAL NUMBERS
# --------------------------------------------------

def serial_menu(store, serials):
    heading("F-02 - SERIAL NUMBER GENERATION")

    print("Generate a serial number for a production order.")
    print("\nAvailable production order: PO-100")

    try:
        po_id = input("Production Order ID: ").strip()
        product_code = input("Product Code (example PUMP): ").strip()
        sequence = int(input("Sequence Number: "))

        serial = build_serial(
            product_code,
            date.today(),
            sequence
        )

        result = register_serial(
            store,
            serial,
            product_code,
            po_id
        )

        serials.append(result.serial_no)

        print("\nSerial registered successfully!")
        print("Serial Number:", result.serial_no)
        print("Production Order:", po_id)
        print("Product:", product_code)
        print("Status:", result.status.value)

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-03: MATERIAL CONSUMPTION
# --------------------------------------------------

def consumption_menu(store):
    heading("F-03 - MATERIAL CONSUMPTION")

    try:
        po_id = input("Production Order ID: ").strip()
        lot_number = input("Material Lot Number: ").strip()
        operation_seq = int(input("Operation Sequence: "))
        quantity = input("Quantity to Consume: ").strip()

        lot = find_lot(store, lot_number)

        before = lot.quantity

        consume_lot(
            store,
            po_id,
            lot.lot_id,
            operation_seq,
            quantity
        )

        print("\nMaterial consumption recorded!")
        print("Production Order:", po_id)
        print("Material Lot:", lot.lot_number)
        print("Quantity Consumed:", quantity, lot.unit)
        print("Previous Quantity:", before, lot.unit)
        print("Remaining Quantity:", lot.quantity, lot.unit)

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-04: LOT SPLIT AND MERGE
# --------------------------------------------------

def split_merge_menu(store):
    heading("F-04 - LOT SPLIT AND MERGE")

    print("1. Split Lot")
    print("2. Merge Lots")

    choice = input("\nEnter choice: ").strip()

    try:
        if choice == "1":
            lot_number = input("Parent Lot Number: ").strip()
            lot = find_lot(store, lot_number)

            print("Available Quantity:", lot.quantity, lot.unit)

            count = int(input("Number of Child Lots (minimum 2): "))

            parts = []

            for i in range(1, count + 1):
                print(f"\nChild Lot {i}")
                number = input("Child Lot Number: ").strip()
                quantity = input("Quantity: ").strip()

                parts.append({
                    "lot_number": number,
                    "quantity": quantity
                })

            children = split_lot(
                store,
                lot.lot_id,
                parts
            )

            print("\nLot split successfully!")
            print("Parent Lot:", lot.lot_number)

            for child in children:
                print(
                    "Child Lot:", child.lot_number,
                    "| Quantity:", child.quantity, child.unit
                )

        elif choice == "2":
            count = int(input("Number of Lots to Merge (minimum 2): "))

            lot_ids = []

            for i in range(1, count + 1):
                number = input(f"Lot Number {i}: ").strip()
                lot = find_lot(store, number)
                lot_ids.append(lot.lot_id)

            new_number = input("New Merged Lot Number: ").strip()

            merged = merge_lots(
                store,
                lot_ids,
                new_number
            )

            print("\nLots merged successfully!")
            print("New Lot:", merged.lot_number)
            print("Total Quantity:", merged.quantity, merged.unit)
            print("Status:", merged.status.value)

        else:
            print("Invalid choice.")

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-05: SHIPMENT
# --------------------------------------------------

def shipment_menu(store, serials):
    heading("F-05 - SHIPMENT MANAGEMENT")

    print("1. Ship Finished Product (Serial)")
    print("2. Ship Lot Quantity")

    choice = input("\nEnter choice: ").strip()

    try:
        ship_id = input("Shipment ID: ").strip()
        customer_id = input("Customer ID: ").strip()

        if choice == "1":
            print("\nAvailable serial numbers:")

            for serial in serials:
                print("-", serial)

            serial_no = input("\nEnter Serial Number: ").strip()

            lines = [{"serial_no": serial_no}]

        elif choice == "2":
            lot_number = input("Lot Number: ").strip()
            lot = find_lot(store, lot_number)
            quantity = input("Quantity to Ship: ").strip()

            lines = [{
                "lot_id": lot.lot_id,
                "qty": quantity
            }]

        else:
            print("Invalid choice.")
            return

        shipment = create_shipment(
            store,
            ship_id,
            customer_id,
            lines,
            date.today()
        )

        print("\nShipment created successfully!")
        print("Shipment ID:", shipment.ship_id)
        print("Customer:", shipment.customer_id)
        print("Ship Date:", shipment.ship_date)

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-06: TRACEABILITY
# --------------------------------------------------

def trace_menu(store):
    heading("F-06 - TRACEABILITY QUERIES")

    print("1. Backward Traceability")
    print("2. Forward Traceability")

    choice = input("\nEnter choice: ").strip()

    try:
        if choice == "1":
            serial = input("Enter Finished Product Serial Number: ").strip()

            result = trace_backward(store, serial=serial)

            print("\nBACKWARD TRACE RESULTS")
            print("Production Orders:", result["production_orders"])

            print("\nMaterial Lots:")

            for lot in result["lot_details"]:
                print(
                    "Item:", lot["item_id"],
                    "| Lot:", lot["lot_number"]
                )

        elif choice == "2":
            lot_number = input("Enter Component Lot Number: ").strip()
            lot = find_lot(store, lot_number)

            result = trace_forward(store, lot.lot_id)

            print("\nFORWARD TRACE RESULTS")
            print("Production Orders:", result["production_orders"])

            print("\nFinished Products:")

            for serial in result["serials"]:
                print("-", serial)

            print("Shipments:", result["shipments"])
            print("Customers:", result["customers"])

        else:
            print("Invalid choice.")

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-07: RECALL SCOPE
# --------------------------------------------------

def recall_menu(store):
    heading("F-07 - RECALL REPORT")

    try:
        lot_number = input("Enter Affected Lot Number: ").strip()

        result = recall_scope(store, lot_number)

        print("\nRECALL REPORT")
        print("Affected Lot:", result["lot_number"])

        print("\nProduction Orders:")

        for po in result["production_orders"]:
            print("-", po)

        print("\nAffected Serial Numbers:")

        for serial in result["serials"]:
            print("-", serial)

        print("\nAffected Shipments:")

        for shipment in result["shipments"]:
            print(
                shipment["ship_id"],
                "| Customer:", shipment["customer_id"]
            )

        print("\nAffected Customers:")

        for customer in result["customers"]:
            print("-", customer)

        print("\nProducts Still in Stock:", result["serials_in_stock"])

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# F-08: HOLD AND RELEASE
# --------------------------------------------------

def hold_release_menu(store):
    heading("F-08 - HOLD AND RELEASE MANAGEMENT")

    try:
        lot_number = input("Enter Lot Number: ").strip()
        lot = find_lot(store, lot_number)

        print("\n1. Place Lot on Hold")
        print("2. Release Lot")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            reason = input("Enter Hold Reason: ").strip()

            place_hold(store, lot.lot_id, reason)

            print("\nLot successfully placed on HOLD.")

        elif choice == "2":
            approval = input("Enter QA Approval Reference: ").strip()

            release_hold(store, lot.lot_id, approval)

            print("\nLot successfully RELEASED.")

        else:
            print("Invalid choice.")

        print("Current Lot Status:", lot.status.value)

    except Exception as error:
        print("Error:", error)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

def show_dashboard(store, steel, serials):
    heading("MANUFACTURING DASHBOARD")

    print("\nRAW MATERIAL LOTS")

    for lot in store.lots.values():
        print(
            "Lot:", lot.lot_number,
            "| Item:", lot.item_id,
            "| Supplier:", lot.supplier_id,
            "| Remaining Quantity:", lot.quantity, lot.unit,
            "| Status:", lot.status.value
        )

    print("\nFINISHED PRODUCTS")

    for serial in serials:
        try:
            product = store.get_serial(serial)
            print(serial, "| Status:", product.status.value)
        except Exception:
            print(serial, "| Not found")

    print("\nSHIPMENTS")

    for ship_id, shipment in store.shipments.items():
        print(
            "Shipment:", ship_id,
            "| Customer:", shipment.customer_id
        )

# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():
    store, steel, serials = setup_demo()

    while True:
        heading("MANUFACTURING TRACEABILITY SYSTEM")

        print("1. Lot Master (F-01)")
        print("2. Generate Serial Numbers (F-02)")
        print("3. Material Consumption (F-03)")
        print("4. Lot Split and Merge (F-04)")
        print("5. Shipment Management (F-05)")
        print("6. Traceability Queries (F-06)")
        print("7. Recall Report (F-07)")
        print("8. Hold and Release Management (F-08)")
        print("9. View Dashboard")
        print("0. Exit")

        print("=" * 55)

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            lot_master_menu(store)

        elif choice == "2":
            serial_menu(store, serials)

        elif choice == "3":
            consumption_menu(store)

        elif choice == "4":
            split_merge_menu(store)

        elif choice == "5":
            shipment_menu(store, serials)

        elif choice == "6":
            trace_menu(store)

        elif choice == "7":
            recall_menu(store)

        elif choice == "8":
            hold_release_menu(store)

        elif choice == "9":
            show_dashboard(store, steel, serials)

        elif choice == "0":
            heading("THANK YOU")
            print("Manufacturing Traceability Demo Completed!")
            break

        else:
            print("\nInvalid choice. Please select 0-9.")

        pause()


if __name__ == "__main__":
    main()
