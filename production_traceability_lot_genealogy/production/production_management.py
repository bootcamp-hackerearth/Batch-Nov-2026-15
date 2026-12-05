
from models import ProductionOrder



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

        # T-03: Prevent consumption of held lots
        if lot.get("status", "Available") == "Hold":
            print("Error: Lot is on HOLD. Production consumption rejected!")
            return

        quantity = float(input("Enter Production Quantity: "))

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        if quantity > lot["quantity"]:
            print("Insufficient raw material quantity!")
            return

        order = ProductionOrder(order_id, lot_id, quantity)

        data["orders"].append({
            "order_id": order.order_id,
            "lot_id": order.lot_id,
            "quantity": order.quantity
        })

        lot["quantity"] -= quantity

        print("Production order created successfully!")

    except ValueError as error:
        print("Invalid input:", error)


def view_orders(data):
    if not data["orders"]:
        print("No production orders available")
        return

    for order in data["orders"]:
        print(order)


def production_menu(data):
    while True:
        print("\n--- PRODUCTION MANAGEMENT ---")
        print("1. Create Production Order")
        print("2. View Production Orders")
        print("3. Back")

        choice = input("Enter choice: ")

        if choice == "1":
            create_order(data)
        elif choice == "2":
            view_orders(data)
        elif choice == "3":
            break
        else:
            print("Invalid choice")
