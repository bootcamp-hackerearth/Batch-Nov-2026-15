
"""Simple Manufacturing Traceability Presentation Demo."""

from datetime import date

from .lots.lot import create_lot
from .production.orders import create_production_order
from .production.consume import consume_lot
from .serials.serial import build_serial, register_serial
from .shipments.ship import create_shipment
from .store import TraceabilityStore
from .trace.backward import trace_backward
from .trace.forward import trace_forward
from .trace.recall import recall_scope


def run_demo():

    store = TraceabilityStore()

    print("\n==============================================")
    print("   MANUFACTURING TRACEABILITY SYSTEM")
    print("==============================================")

    # STEP 1: Receive Raw Materials
    steel = create_lot(
        store,
        item_id="STEEL",
        lot_number="STEEL-100",
        quantity=100,
        unit="kg",
        supplier_id="SUPPLIER-A",
    )

    print("\nSTEP 1: RAW MATERIAL RECEIVED")
    print("----------------------------------------------")
    print("Supplier       : SUPPLIER-A")
    print("Material       : Steel")
    print("Lot Number     :", steel.lot_number)
    print("Quantity       : 100 kg")

    # STEP 2: Start Production
    create_production_order(
        store,
        po_id="PO-100",
        item_id="PUMP",
        qty_planned=3,
    )

    consume_lot(
        store,
        "PO-100",
        steel.lot_id,
        operation_seq=1,
        qty=20,
    )

    print("\nSTEP 2: PRODUCTION STARTED")
    print("----------------------------------------------")
    print("Production Order : PO-100")
    print("Product          : Water Pump")
    print("Planned Quantity : 2")
    print("Steel Consumed   : 20 kg")

    # STEP 3: Register Finished Products
    serial_numbers = []

    for number in (1, 2, 3):
        serial = build_serial(
            "PUMP",
            date(2026, 12, 4),
            number,
        )

        result = register_serial(
            store,
            serial,
            "PUMP",
            "PO-100",
        )

        serial_numbers.append(result.serial_no)

    print("\nSTEP 3: FINISHED PRODUCTS")
    print("----------------------------------------------")

    for serial in serial_numbers:
        print("Product Serial Number:", serial)

    # STEP 4: Ship Product to Customer
    create_shipment(
        store,
        "SHIP-100",
        "CUST-A",
        [{"serial_no": serial_numbers[0]},{"serial_no": serial_numbers[1]},],
        date(2026, 12, 4),
    )

    print("\nSTEP 4: PRODUCT SHIPPED")
    print("----------------------------------------------")
    print("Shipment ID :", "SHIP-100")
    print("Customer    :", "CUSTOMER-A")
    print("Product     :", serial_numbers[0])
    print("Stock       :", serial_numbers[1])

    # STEP 5: Backward Traceability
    backward = trace_backward(
        store,
        serial=serial_numbers[0],
    )

    print("\nSTEP 5: BACKWARD TRACEABILITY")
    print("----------------------------------------------")
    print("Question: Where did this pump come from?")
    print("Product:", serial_numbers[0])
    print("Production Orders:", backward["production_orders"])

    for lot in backward["lot_details"]:
        print(
            "Material:",
            lot["item_id"],
            "| Lot:",
            lot["lot_number"],
        )

    # STEP 6: Forward Traceability
    forward = trace_forward(store, steel.lot_id)

    print("\nSTEP 6: FORWARD TRACEABILITY")
    print("----------------------------------------------")
    print("Question: Where did this steel go?")
    print("Starting Lot:", steel.lot_number)
    print("Production Orders:", forward["production_orders"])

    print("Affected Products:")
    for serial in forward["serials"]:
        print(" -", serial)

    print("Shipments:", forward["shipments"])
    print("Customers:", forward["customers"])

    print("\n==============================================")
    print("        COMPLETED")
    print("==============================================")
        # STEP 7: Recall Scope
    recall = recall_scope(store, steel.lot_number)

    print("\nSTEP 7: RECALL SCOPE")
    print("----------------------------------------------")
    print("Affected Lot:", recall["lot_number"])
    print("Affected Customers:", recall["customers"])
    print("Products Still in Stock:", recall["serials_in_stock"])

    unshipped_serial = serial_numbers[2]

    return {
        "recall": recall,
        "unshipped_serial": unshipped_serial,
    }


if __name__ == "__main__":
    run_demo()
