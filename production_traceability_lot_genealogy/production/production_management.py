
from models import ProductionOrder
from datetime import datetime, timezone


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
        data["orders"].append({
            "order_id": order.order_id,
            "lot_id": order.lot_id,
            "quantity": order.quantity
        })

        # Create consumption record
        data.setdefault("consumptions", [])

        data["consumptions"].append({
            "production_order": order_id,
            "operation_seq": operation_seq,
            "lot_id": lot_id,
            "qty_used": quantity,
            "consumed_at": datetime.now(timezone.utc).isoformat()
        })

        # Reduce lot quantity
        lot["quantity"] -= quantity

        if lot["quantity"] == 0:
            lot["status"] = "Consumed"

        print("Production order created successfully!")
        print("Consumption recorded successfully!")

    except ValueError as error:
        print("Invalid input:", error)


def view_orders(data):
    if not data["orders"]:
        print("No production orders available")
        return

    print("\n--- PRODUCTION ORDERS ---")

    for order in data["orders"]:
        print(order)


def view_consumptions(data):
    consumptions = data.get("consumptions", [])

    if not consumptions:
        print("No consumption records available")
        return

    print("\n--- CONSUMPTION RECORDS ---")

    for record in consumptions:
        print("--------------------------------")
        print("Production Order:", record["production_order"])
        print("Operation Sequence:", record["operation_seq"])
        print("Lot ID:", record["lot_id"])
        print("Quantity Used:", record["qty_used"])
        print("Consumed At:", record["consumed_at"])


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
