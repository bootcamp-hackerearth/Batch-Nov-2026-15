
import uuid
from datetime import datetime, timezone

from models import Lot


def generate_lot_id():
    """Generate a unique system Lot ID."""
    return f"LOT-{uuid.uuid4().hex[:8].upper()}"


def add_lot(data):
    try:
        print("\n--- ADD NEW LOT ---")
        print("Enter the raw material details.")
        print("Examples are provided for reference.\n")

        material = input("Material (e.g., Steel): ").strip()

        item_id = input(
            "Item ID (e.g., STEEL-001): "
        ).strip().upper()

        lot_number = input(
            "Lot Number (e.g., BATCH-2026-001): "
        ).strip().upper()

        quantity = float(input(
            "Quantity (e.g., 500): "
        ))

        unit = input(
            "Unit (kg/pcs/litres): "
        ).strip().lower()

        supplier_id = input(
            "Supplier ID (e.g., SUP-001): "
        ).strip().upper()

        supplier_lot_no = input(
            "Supplier Lot Number (e.g., ABC-2026-567): "
        ).strip().upper()

        # Validate mandatory fields
        if not all([
            material,
            item_id,
            lot_number,
            unit,
            supplier_id,
            supplier_lot_no
        ]):
            raise ValueError("All fields are mandatory.")

        # Validate quantity
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        # Validate supported units
        valid_units = {"kg", "g", "pcs", "litres", "ml"}

        if unit not in valid_units:
            raise ValueError(
                "Invalid unit. Use kg, g, pcs, litres or ml."
            )

        # Check uniqueness:
        # (item_id, supplier_id, lot_number)
        for lot in data["lots"]:
            if (
                lot.get("item_id", "").upper() == item_id
                and lot.get("supplier_id", "").upper() == supplier_id
                and lot.get("lot_number", "").upper() == lot_number
            ):
                print("\nDuplicate lot! Lot already exists.")
                return

        # Generate system Lot ID
        lot_id = generate_lot_id()

        # Generate receiving timestamp
        received_at = datetime.now(timezone.utc).isoformat()

        # Create Lot object
        lot = Lot(lot_id, material, quantity)

        # Store complete lot master record
        lot_record = {
            "lot_id": lot.lot_id,
            "material": material,
            "item_id": item_id,
            "lot_number": lot_number,
            "quantity": lot.quantity,
            "unit": unit,
            "received_at": received_at,
            "supplier_id": supplier_id,
            "supplier_lot_no": supplier_lot_no,
            "status": lot.status
        }

        data["lots"].append(lot_record)

        print("\nLot added successfully!")
        print("-" * 40)
        print("Generated Lot ID:", lot_id)
        print("Material:", material)
        print("Item ID:", item_id)
        print("Lot Number:", lot_number)
        print("Quantity:", quantity, unit)
        print("Supplier ID:", supplier_id)
        print("Supplier Lot Number:", supplier_lot_no)
        print("Status:", lot.status)
        print("Received At:", received_at)
        print("-" * 40)

    except ValueError as error:
        print("\nInvalid input:", error)


def view_lots(data):
    if not data["lots"]:
        print("\nNo lots available.")
        return

    print("\n--- ALL LOTS ---")

    for lot in data["lots"]:
        print("-" * 45)

        print("Lot ID:", lot.get("lot_id"))
        print("Material:", lot.get("material"))
        print("Item ID:", lot.get("item_id", "Not Available"))
        print("Lot Number:", lot.get("lot_number", "Not Available"))
        print("Quantity:", lot.get("quantity"))
        print("Unit:", lot.get("unit", "Not Available"))
        print("Supplier ID:", lot.get("supplier_id", "Not Available"))
        print("Supplier Lot Number:", lot.get("supplier_lot_no", "Not Available"))
        print("Received At:", lot.get("received_at", "Not Available"))
        print("Status:", lot.get("status"))

    print("-" * 45)


def search_lot(data):
    lot_id = input("\nEnter Lot ID: ").strip().upper()

    for lot in data["lots"]:
        if lot.get("lot_id", "").upper() == lot_id:
            print("\n--- LOT FOUND ---")

            for key, value in lot.items():
                print(f"{key}: {value}")

            return

    print("\nLot not found.")


def update_quantity(data):
    print("\nDirect quantity updates are disabled.")
    print("Use Split, Merge or Production Consumption")
    print("to maintain quantity accuracy and genealogy history.")


def lot_menu(data):
    while True:
        print("\n--- LOT MANAGEMENT ---")
        print("1. Add Lot")
        print("2. View Lots")
        print("3. Search Lot")
        print("4. Quantity Update (Disabled)")
        print("5. Back")

        choice = input("\nEnter choice: ").strip()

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
            print("Invalid choice. Please select 1-5.")


