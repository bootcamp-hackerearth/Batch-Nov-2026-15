from models import ProductionOrder
from datetime import datetime, timezone

# CREATE PRODUCTION ORDER

def create_order(data):
    try:
        order_id = input("Enter Order ID: ").strip()

        if any(order["order_id"] == order_id
               for order in data["orders"]):
            print("Order already exists!")
            return

        lot_id = input("Enter Raw Material Lot ID: ").strip()

        lot = next(
            (item for item in data["lots"]
             if item["lot_id"] == lot_id),
            None
        )

        if lot is None:
            print("Lot not found!")
            return

        if lot.get("status", "Available") == "Hold":
            print("Error: Lot is on HOLD. Consumption rejected!")
            return

        if lot.get("status", "Available") == "Consumed":
            print("Error: Lot is already consumed!")
            return

        quantity = float(input("Enter Production Quantity: "))

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        if quantity > lot["quantity"]:
            print("Insufficient raw material quantity!")
            return

        operation_seq = int(input("Enter Operation Sequence: "))

        if operation_seq <= 0:
            raise ValueError("Operation sequence must be positive")

        order = ProductionOrder(order_id, lot_id, quantity)

        # Create production order
        order_record = {
            "order_id": order.order_id,
            "lot_id": order.lot_id,
            "quantity": order.quantity
        }

        data["orders"].append(order_record)

        # Create consumption record
        data.setdefault("consumptions", [])

        consumption_record = {
            "production_order": order_id,
            "operation_seq": operation_seq,
            "lot_id": lot_id,
            "qty_used": quantity,
            "consumed_at": datetime.now(timezone.utc).isoformat()
        }

        data["consumptions"].append(consumption_record)

        # Reduce lot quantity
        lot["quantity"] -= quantity

        if lot["quantity"] == 0:
            lot["status"] = "Consumed"

        # Display success summary
        print("\n" + "=" * 80)
        print("                PRODUCTION ORDER CREATED SUCCESSFULLY")
        print("=" * 80)

        print("Order ID       :", order_id)
        print("Raw Material Lot:", lot_id)
        print("Operation Seq  :", operation_seq)

        print("-" * 80)

        print(
            "{:<5} {:<20} {:<18} {:<15}".format(
                "No.", "ORDER ID", "LOT ID", "QUANTITY"
            )
        )

        print("-" * 80)

        print(
            "{:<5} {:<20} {:<18} {:<15}".format(
                1,
                order_id,
                lot_id,
                "{} {}".format(quantity, lot.get("unit", ""))
            )
        )

        print("-" * 80)
        print("Remaining Lot Quantity:", lot["quantity"], lot.get("unit", ""))
        print("Consumption recorded successfully!")
        print("=" * 80)

    except ValueError as error:
        print("Invalid input:", error)

# VIEW ORDERS

def view_orders(data):
    if not data["orders"]:
        print("No production orders available")
        return

    print("\n" + "=" * 75)
    print("                    PRODUCTION ORDERS")
    print("=" * 75)

    print(
        "{:<5} {:<20} {:<20} {:<15}".format(
            "No.", "ORDER ID", "LOT ID", "QUANTITY"
        )
    )

    print("-" * 75)

    for index, order in enumerate(data["orders"], start=1):
        print(
            "{:<5} {:<20} {:<20} {:<15}".format(
                index,
                order.get("order_id", "N/A"),
                order.get("lot_id", "N/A"),
                order.get("quantity", "N/A")
            )
        )

    print("=" * 75)
    print("Total Production Orders:", len(data["orders"]))

# VIEW CONSUMED LOT

def view_consumptions(data):
    consumptions = data.get("consumptions", [])

    if not consumptions:
        print("No consumption records available")
        return

    print("\n" + "=" * 105)
    print("                    MATERIAL CONSUMPTION RECORDS")
    print("=" * 105)

    print(
        "{:<5} {:<18} {:<10} {:<18} {:<15} {:<30}".format(
            "No.",
            "ORDER ID",
            "OP.SEQ",
            "LOT ID",
            "QTY USED",
            "CONSUMED AT"
        )
    )

    print("-" * 105)

    for index, record in enumerate(consumptions, start=1):
        print(
            "{:<5} {:<18} {:<10} {:<18} {:<15} {:<30}".format(
                index,
                record.get("production_order", "N/A"),
                record.get("operation_seq", "N/A"),
                record.get("lot_id", "N/A"),
                record.get("qty_used", "N/A"),
                record.get("consumed_at", "N/A")
            )
        )

    print("=" * 105)
    print("Total Consumption Records:", len(consumptions))

# PRODUCTION MENU

def production_menu(data):
    while True:
        print("\n--- PRODUCTION MANAGEMENT ---")
        print("1. Create Production Order")
        print("2. View Production Orders")
        print("3. View Consumption Records")
        print("4. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_order(data)
        elif choice == "2":
            view_orders(data)
        elif choice == "3":
            view_consumptions(data)
        elif choice == "4":
            break
        else:
            print("Invalid choice")
