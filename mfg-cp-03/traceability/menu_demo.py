
"""Menu-Driven Manufacturing Traceability System Demo."""

from datetime import date
from .store import TraceabilityStore
from .lots.lot import create_lot
from .production.orders import create_production_order
from .production.consume import consume_lot
from .serials.serial import build_serial, register_serial
from .shipments.ship import create_shipment
from .holds.hold import place_hold, release_hold
from .trace.backward import trace_backward
from .trace.forward import trace_forward
from .trace.recall import recall_scope


def heading(title):
    print("\n" + "=" * 55)
    print(title.center(55))
    print("=" * 55)


def setup_demo():
    """Create sample manufacturing data for demonstration."""

    store = TraceabilityStore()

    # Receive raw material
    steel = create_lot(
        store,
        item_id="STEEL",
        lot_number="STEEL-100",
        quantity=100,
        unit="kg",
        supplier_id="SUPPLIER-A"
    )

    # Create production order
    create_production_order(
        store,
        po_id="PO-100",
        item_id="PUMP",
        qty_planned=2
    )

    # Consume raw material
    consume_lot(
        store,
        "PO-100",
        steel.lot_id,
        1,
        20
    )

    # Register finished products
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

    # Ship first product
    create_shipment(
        store,
        "SHIP-100",
        "CUSTOMER-A",
        [{"serial_no": serials[0]}],
        date.today()
    )

    return store, steel, serials


def show_dashboard(store, steel, serials):

    heading("MANUFACTURING DASHBOARD")

    print("Raw Material       : Steel")
    print("Lot Number         :", steel.lot_number)
    print("Supplier           :", steel.supplier_id)
    print("Remaining Quantity :", steel.quantity, steel.unit)

    print("\nProduction Details")
    print("------------------")
    print("Production Order   : PO-100")
    print("Product            : Water Pump")
    print("Planned Quantity   : 2")
    print("Material Consumed  : 20 kg")

    print("\nFinished Products")
    print("-----------------")

    for serial in serials:
        product = store.get_serial(serial)
        print(serial, "| Status:", product.status.value)

    print("\nShipments")
    print("---------")

    for ship_id, shipment in store.shipments.items():
        print(
            "Shipment:", ship_id,
            "| Customer:", shipment.customer_id
        )


def backward_trace_menu(store, serials):

    heading("BACKWARD TRACEABILITY")

    print("Available Product Serial Numbers:")

    for serial in serials:
        print("-", serial)

    serial = input("\nEnter serial number: ").strip()

    try:
        result = trace_backward(store, serial=serial)

        print("\nTRACE RESULTS")
        print("-----------------------------")
        print("Product Serial:", serial)
        print("Production Orders:", result["production_orders"])

        print("\nMaterials Used:")

        for lot in result["lot_details"]:
            print(
                "Material:", lot["item_id"],
                "| Lot:", lot["lot_number"]
            )

        print("\nBackward trace completed successfully.")

    except Exception as error:
        print("Error:", error)


def forward_trace_menu(store, steel):

    heading("FORWARD TRACEABILITY")

    print("Starting Material:", steel.lot_number)

    try:
        result = trace_forward(store, steel.lot_id)

        print("\nTRACE RESULTS")
        print("-----------------------------")

        print("Production Orders:", result["production_orders"])

        print("\nAffected Products:")

        for serial in result["serials"]:
            print("-", serial)

        print("\nShipments:", result["shipments"])
        print("Customers:", result["customers"])

        print("\nForward trace completed successfully.")

    except Exception as error:
        print("Error:", error)


def recall_menu(store):

    heading("PRODUCT RECALL MANAGEMENT")

    lot_number = input("Enter affected lot number: ").strip()

    try:
        result = recall_scope(store, lot_number)

        print("\nRECALL REPORT")
        print("-----------------------------")

        print("Affected Lot:", result["lot_number"])

        print("\nAffected Production Orders:")

        for po in result["production_orders"]:
            print("-", po)

        print("\nAffected Products:")

        for serial in result["serials"]:
            print("-", serial)

        print("\nAffected Shipments:")

        for shipment in result["shipments"]:
            print(
                shipment["ship_id"],
                "| Customer:",
                shipment["customer_id"]
            )

        print("\nAffected Customers:")

        for customer in result["customers"]:
            print("-", customer)

        print("\nProducts Still in Stock:", result["serials_in_stock"])
        print("Recall report generated successfully.")

    except Exception as error:
        print("Error:", error)


def hold_menu(store):

    heading("QUALITY HOLD MANAGEMENT")

    lot_number = input("Enter lot number: ").strip()

    lots = store.lots_by_number(lot_number)

    if not lots:
        print("Lot not found.")
        return

    lot = lots[0]

    print("\n1. Place Hold")
    print("2. Release Hold")

    choice = input("\nSelect option: ").strip()

    try:
        if choice == "1":

            reason = input("Enter hold reason: ").strip()

            place_hold(store, lot.lot_id, reason)

            print("\nLot successfully placed on HOLD.")

        elif choice == "2":

            approval = input("Enter QA approval reference: ").strip()

            release_hold(store, lot.lot_id, approval)

            print("\nLot successfully RELEASED.")

        else:
            print("Invalid option.")

        print("Current Status:", lot.status.value)

    except Exception as error:
        print("Error:", error)


def main():

    store, steel, serials = setup_demo()

    while True:

        heading("MANUFACTURING TRACEABILITY SYSTEM")

        print("1. View Manufacturing Dashboard")
        print("2. Backward Traceability")
        print("3. Forward Traceability")
        print("4. Product Recall Report")
        print("5. Quality Hold / Release")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            show_dashboard(store, steel, serials)

        elif choice == "2":
            backward_trace_menu(store, serials)

        elif choice == "3":
            forward_trace_menu(store, steel)

        elif choice == "4":
            recall_menu(store)

        elif choice == "5":
            hold_menu(store)

        elif choice == "0":
            heading("THANK YOU")
            print("Manufacturing Traceability Demo Completed!")
            break

        else:
            print("\nInvalid choice. Please select again.")


if __name__ == "__main__":
    main()
