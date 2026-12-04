
def hold_lot(data):
    lot_id = input("Enter Lot ID: ")

    for lot in data["lots"]:
        if lot["lot_id"] == lot_id:

            if lot["status"] == "Hold":
                print("Lot is already on hold")
                return

            lot["status"] = "Hold"
            print("Lot placed on hold successfully!")
            return

    print("Lot not found")


def release_lot(data):
    lot_id = input("Enter Lot ID: ")

    for lot in data["lots"]:
        if lot["lot_id"] == lot_id:

            if lot["status"] == "Available":
                print("Lot is already available")
                return

            lot["status"] = "Available"
            print("Lot released successfully!")
            return

    print("Lot not found")


def view_lot_status(data):
    for lot in data["lots"]:
        print(lot["lot_id"], "-", lot["status"])


def hold_menu(data):
    while True:
        print("\n--- HOLD / RELEASE LOT ---")
        print("1. Hold Lot")
        print("2. Release Lot")
        print("3. View Lot Status")
        print("4. Back")

        choice = input("Enter choice: ")

        if choice == "1":
            hold_lot(data)
        elif choice == "2":
            release_lot(data)
        elif choice == "3":
            view_lot_status(data)
        elif choice == "4":
            break
        else:
            print("Invalid choice")
