
from models import Lot


def add_lot(data):
    try:
        lot_id = input("Enter Lot ID: ")

        if any(lot["lot_id"] == lot_id for lot in data["lots"]):
            print("Lot already exists!")
            return

        material = input("Enter Material: ")
        quantity = float(input("Enter Quantity: "))

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        lot = Lot(lot_id, material, quantity)

        data["lots"].append({
            "lot_id": lot.lot_id,
            "material": lot.material,
            "quantity": lot.quantity,
            "status": lot.status
        })

        print("Lot added successfully!")

    except ValueError as error:
        print("Invalid input:", error)


def view_lots(data):
    if not data["lots"]:
        print("No lots available")
        return

    for lot in data["lots"]:
        print(lot)


def search_lot(data):
    lot_id = input("Enter Lot ID: ")

    for lot in data["lots"]:
        if lot["lot_id"] == lot_id:
            print(lot)
            return

    print("Lot not found")


def update_quantity(data):
    try:
        lot_id = input("Enter Lot ID: ")

        for lot in data["lots"]:
            if lot["lot_id"] == lot_id:
                if lot["status"] == "Hold":
                    print("Cannot update a lot on hold")
                    return

                quantity = float(input("Enter new quantity: "))

                if quantity < 0:
                    raise ValueError("Quantity cannot be negative")

                lot["quantity"] = quantity
                print("Quantity updated!")
                return

        print("Lot not found")

    except ValueError as error:
        print("Invalid input:", error)


def lot_menu(data):
    while True:
        print("\n--- LOT MANAGEMENT ---")
        print("1. Add Lot")
        print("2. View Lots")
        print("3. Search Lot")
        print("4. Update Quantity")
        print("5. Back")

        choice = input("Enter choice: ")

        if choice == "1":
            add_lot(data)
        elif choice == "2":
            view_lots(data)
        elif choice == "3":
            search_lot(data)
        elif choice == "4":
            update_quantity(data)
        elif choice == "5":
            break
        else:
            print("Invalid choice")
