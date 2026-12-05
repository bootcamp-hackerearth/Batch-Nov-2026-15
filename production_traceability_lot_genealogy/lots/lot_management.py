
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

        material = input("Material (e.g., Battery): ").strip()

        item_id = input(
            "Item ID (e.g., Battery-001): "
        ).strip().upper()

        lot_number = input(
            "Lot Number (e.g., BATCH-2026-001): "
        ).strip().upper()

        quantity = float(input(
            "Quantity (e.g., 500): "
        ))

        unit = input(
            "Unit (KG/piece/litres): "
        ).strip().lower()

        supplier_id = input(
            "Supplier ID (e.g., Supplier-001): "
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
    


def create_lot_record(parent, quantity, lot_number, reason):
    """Create a child lot using parent lot information."""

    return {
        "lot_id": generate_lot_id(),
        "material": parent["material"],
        "item_id": parent["item_id"],
        "lot_number": lot_number,
        "quantity": quantity,
        "unit": parent["unit"],
        "received_at": datetime.now(timezone.utc).isoformat(),
        "supplier_id": parent["supplier_id"],
        "supplier_lot_no": parent["supplier_lot_no"],
        "status": "Available",
        "parent_lot_id": parent["lot_id"],
        "creation_reason": reason
    }


def record_genealogy(data, link_type, parent_id, child_id,
                     quantity, reason):

    data["genealogy_links"].append({
        "link_id": str(uuid.uuid4()),
        "link_type": link_type,
        "parent_lot_id": parent_id,
        "child_lot_id": child_id,
        "quantity": quantity,
        "reason": reason,
        "created_at": datetime.now(timezone.utc).isoformat()
    })


def split_lot(data):
    try:
        print("\n--- SPLIT LOT ---")

        lot_id = input("Enter Parent Lot ID: ").strip().upper()

        parent = next(
            (lot for lot in data["lots"]
             if lot["lot_id"] == lot_id),
            None
        )

        if parent is None:
            print("Parent lot not found.")
            return

        if parent["status"] != "Available":
            print("Only Available lots can be split.")
            return

        if not all(parent.get(field) for field in (
            "item_id", "unit", "supplier_id"
        )):
            print("Lot master information is incomplete.")
            return

        child_count = int(input("Enter number of child lots: "))

        if child_count < 2:
            raise ValueError("A split must create at least two child lots.")

        children = []
        total_quantity = 0.0
        existing_keys = {
            (
                lot.get("item_id", "").upper(),
                lot.get("supplier_id", "").upper(),
                lot.get("lot_number", "").upper()
            )
            for lot in data["lots"]
        }

        for index in range(child_count):
            print(f"\nChild Lot {index + 1}")

            lot_number = input("Enter Child Lot Number: ").strip().upper()
            quantity = float(input("Enter Child Quantity: "))

            if not lot_number:
                raise ValueError("Child lot number is mandatory.")

            if quantity <= 0:
                raise ValueError("Child quantity must be positive.")

            unique_key = (
                parent["item_id"].upper(),
                parent["supplier_id"].upper(),
                lot_number
            )

            if unique_key in existing_keys:
                raise ValueError("Duplicate child lot number.")

            existing_keys.add(unique_key)

            children.append((lot_number, quantity))
            total_quantity += quantity

        if abs(total_quantity - float(parent["quantity"])) > 1e-9:
            raise ValueError(
                f"Quantity mismatch! Parent: {parent['quantity']} "
                f"{parent['unit']}, Children total: {total_quantity} "
                f"{parent['unit']}"
            )

        reason = input("Enter Split Reason: ").strip()

        if not reason:
            raise ValueError("Split reason is mandatory.")

        # Create all child records after validation
        new_lots = []

        for lot_number, quantity in children:
            child = create_lot_record(
                parent, quantity, lot_number, reason
            )
            new_lots.append(child)

        # Record parent-child genealogy
        for child in new_lots:
            record_genealogy(
                data,
                "SPLIT",
                parent["lot_id"],
                child["lot_id"],
                child["quantity"],
                reason
            )

        data["lots"].extend(new_lots)

        # Update parent snapshot
        parent["quantity"] = 0
        parent["status"] = "Consumed"

        print("\nLot split successfully!")

        for child in new_lots:
            print(
                child["lot_id"],
                child["quantity"],
                child["unit"]
            )

    except ValueError as error:
        print("Invalid input:", error)


def merge_lots(data):
    try:
        print("\n--- MERGE LOTS ---")

        lot_ids = input(
            "Enter Parent Lot IDs separated by commas: "
        ).strip().upper()

        parent_ids = [
            value.strip() for value in lot_ids.split(",")
        ]

        if len(parent_ids) < 2 or len(set(parent_ids)) != len(parent_ids):
            raise ValueError("Enter at least two different Lot IDs.")

        parents = []

        for lot_id in parent_ids:
            parent = next(
                (lot for lot in data["lots"]
                 if lot["lot_id"] == lot_id),
                None
            )

            if parent is None:
                raise ValueError(f"Lot {lot_id} not found.")

            if parent["status"] != "Available":
                raise ValueError(f"Lot {lot_id} is not Available.")

            parents.append(parent)

        # Check lot compatibility
        first = parents[0]

        for parent in parents:
            if (
                parent.get("item_id") != first.get("item_id")
                or parent.get("unit") != first.get("unit")
            ):
                raise ValueError(
                    "Only lots with the same Item ID and Unit "
                    "can be merged."
                )

            if not all(parent.get(field) for field in (
                "item_id", "unit", "supplier_id"
            )):
                raise ValueError("Parent lot master data is incomplete.")

        total_quantity = sum(
            float(parent["quantity"]) for parent in parents
        )

        lot_number = input("Enter New Lot Number: ").strip().upper()

        if not lot_number:
            raise ValueError("Lot number is mandatory.")

        reason = input("Enter Merge Reason: ").strip()

        if not reason:
            raise ValueError("Merge reason is mandatory.")

        # Use a common supplier when all parents share one.
        suppliers = {p["supplier_id"] for p in parents}

        new_supplier = (
            first["supplier_id"]
            if len(suppliers) == 1
            else "MULTIPLE"
        )

        duplicate = any(
            lot.get("item_id", "").upper() == first["item_id"].upper()
            and lot.get("supplier_id", "").upper() == new_supplier.upper()
            and lot.get("lot_number", "").upper() == lot_number
            for lot in data["lots"]
        )

        if duplicate:
            raise ValueError("Duplicate merged lot number.")

        child = {
            "lot_id": generate_lot_id(),
            "material": first["material"],
            "item_id": first["item_id"],
            "lot_number": lot_number,
            "quantity": total_quantity,
            "unit": first["unit"],
            "received_at": datetime.now(timezone.utc).isoformat(),
            "supplier_id": new_supplier,
            "supplier_lot_no": (
                first["supplier_lot_no"]
                if len(suppliers) == 1
                else "MULTIPLE"
            ),
            "status": "Available",
            "parent_lot_ids": parent_ids,
            "creation_reason": reason
        }

        # Record every parent-child relationship
        for parent in parents:
            record_genealogy(
                data,
                "MERGE",
                parent["lot_id"],
                child["lot_id"],
                float(parent["quantity"]),
                reason
            )

        data["lots"].append(child)

        for parent in parents:
            parent["quantity"] = 0
            parent["status"] = "Consumed"

        print("\nLots merged successfully!")
        print("New Lot ID:", child["lot_id"])
        print("Total Quantity:", total_quantity, child["unit"])

    except ValueError as error:
        print("Invalid input:", error)




def lot_menu(data):
    while True:
        print("\n--- LOT MANAGEMENT ---")
        print("1. Add Lot")
        print("2. View Lots")
        print("3. Search Lot")
        print("4. Split Lot")
        print("5. Merge Lots")
        print("6. Back")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            add_lot(data)

        elif choice == "2":
            view_lots(data)

        elif choice == "3":
            search_lot(data)

        elif choice == "4":
            split_lot(data)

        elif choice == "5":
            merge_lots(data)

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please select 1-6.")


