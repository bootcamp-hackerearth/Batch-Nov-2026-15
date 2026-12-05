
from datetime import datetime, timezone


def hold_lot(data):
    lot_id = input("Enter Lot ID: ").strip()

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == lot_id),
        None
    )

    if lot is None:
        print("Lot not found!")
        return

    if lot.get("status", "Available") == "Hold":
        print("Lot is already on hold")
        return

    if lot.get("status") == "Consumed":
        print("Consumed lot cannot be placed on hold")
        return

    reason = input("Enter Hold Reason: ").strip()

    if not reason:
        print("Hold reason is mandatory!")
        return

    lot["status"] = "Hold"
    lot["hold_reason"] = reason
    lot["hold_date"] = datetime.now(timezone.utc).isoformat()

    print("Lot placed on hold successfully!")


def release_lot(data):
    lot_id = input("Enter Lot ID: ").strip()

    lot = next(
        (item for item in data["lots"]
         if item["lot_id"] == lot_id),
        None
    )

    if lot is None:
        print("Lot not found!")
        return

    if lot.get("status", "Available") != "Hold":
        print("Lot is not currently on hold")
        return

    approval_ref = input(
        "Enter Quality Approval Reference: "
    ).strip()

    if not approval_ref:
        print("Quality approval reference is mandatory!")
        return

    lot["status"] = "Available"
    lot["quality_approval_ref"] = approval_ref
    lot["release_date"] = datetime.now(timezone.utc).isoformat()

    print("Lot released successfully!")


def view_lot_status(data):
    if not data["lots"]:
        print("No lots available")
        return

    print("\n--- LOT STATUS ---")

    for lot in data["lots"]:
        print("\nLot ID:", lot["lot_id"])
        print("Status:", lot.get("status", "Available"))

        if lot.get("hold_reason"):
            print("Hold Reason:", lot["hold_reason"])

        if lot.get("quality_approval_ref"):
            print(
                "Quality Approval:",
                lot["quality_approval_ref"]
            )

        if lot.get("hold_date"):
            print("Hold Date:", lot["hold_date"])

        if lot.get("release_date"):
            print("Release Date:", lot["release_date"])


def hold_menu(data):
    while True:
        print("\n--- HOLD / RELEASE LOT ---")
        print("1. Hold Lot")
        print("2. Release Lot")
        print("3. View Lot Status")
        print("4. Back")

        choice = input("Enter choice: ").strip()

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
