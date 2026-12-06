import uuid
import math
from datetime import datetime, timezone
from models import Lot

# SUPPORTED UNITS

VALID_UNITS = {
    "kg": "kg",
    "g": "g",
    "piece": "piece",
    "pieces": "piece",
    "pcs": "piece",
    "litre": "litres",
    "litres": "litres",
    "liter": "litres",
    "liters": "litres",
    "ml": "ml"
}

# GENERATING LOT ID - UNIQUE ONE

def generate_lot_id():
    """Generate a unique system Lot ID."""
    return f"LOT-{uuid.uuid4().hex[:8].upper()}"


def get_unique_lot_id(data):
    """Generate a Lot ID that does not already exist."""
    existing_ids = {
        lot.get("lot_id") for lot in data["lots"]
    }

    lot_id = generate_lot_id()

    while lot_id in existing_ids:
        lot_id = generate_lot_id()

    return lot_id

def generate_child_lot_number(data, parent):
    """Generate a unique child lot number."""

    existing_numbers = {
        (
            lot.get("item_id", "").upper(),
            lot.get("supplier_id", "").upper(),
            lot.get("lot_number", "").upper()
        )
        for lot in data["lots"]
    }

    while True:
        child_number = "CH-" + uuid.uuid4().hex[:8].upper()

        unique_key = (
            parent["item_id"].upper(),
            parent["supplier_id"].upper(),
            child_number
        )

        if unique_key not in existing_numbers:
            return child_number

# DISPLAYING LOT DETAILS

def display_lot_details(lot):
    """Display lot information in a readable format."""

    print("\n" + "=" * 55)
    print("                 LOT DETAILS")
    print("=" * 55)

    print("\nLOT ID:", lot.get("lot_id", "N/A"))

    print("\n[MATERIAL INFORMATION]")
    print("Material         :", lot.get("material", "N/A"))
    print("Item ID          :", lot.get("item_id", "N/A"))
    print("Lot Number       :", lot.get("lot_number", "N/A"))

    print("\n[QUANTITY INFORMATION]")
    print(
        "Quantity         :",
        lot.get("quantity", "N/A"),
        lot.get("unit", "")
    )

    print("\n[SUPPLIER INFORMATION]")
    print("Supplier ID      :", lot.get("supplier_id", "N/A"))
    print("Supplier Lot No  :", lot.get("supplier_lot_no", "N/A"))

    print("\n[RECEIPT INFORMATION]")
    print("Received At      :", lot.get("received_at", "N/A"))

    print("\n[STATUS]")
    print("Status           :", lot.get("status", "N/A"))

    print("=" * 55)

# ADDING LOT

def add_lot(data):
    try:
        print("\n--- ADD NEW LOT ---")
        print("Enter the raw material details.")
        print("Examples are provided for reference.\n")

        material = input(
            "Material (e.g., Battery): "
        ).strip().title()

        item_id = input(
            "Item ID (e.g., Battery-001): "
        ).strip().upper()

        lot_number = input(
            "Lot Number (e.g., BATCH-2026-001): "
        ).strip().upper()

        quantity = float(input(
            "Quantity (e.g., 500): "
        ).strip())

        unit_input = input(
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
            unit_input,
            supplier_id,
            supplier_lot_no
        ]):
            raise ValueError("All fields are mandatory.")

        # Validate quantity
        if not math.isfinite(quantity) or quantity <= 0:
            raise ValueError(
                "Quantity must be a finite number greater than zero."
            )

        # Validate and normalize unit
        if unit_input not in VALID_UNITS:
            raise ValueError(
                "Invalid unit. Use KG, G, PIECE, PCS, LITRES or ML."
            )

        unit = VALID_UNITS[unit_input]

        # Check duplicate internal lot entry
        for lot in data["lots"]:

            existing_item = str(
                lot.get("item_id", "")
            ).upper()

            existing_supplier = str(
                lot.get("supplier_id", "")
            ).upper()

            existing_lot_number = str(
                lot.get("lot_number", "")
            ).upper()

            existing_supplier_lot = str(
                lot.get("supplier_lot_no", "")
            ).upper()

            # Same internal lot number for same item and supplier
            if (
                existing_item == item_id
                and existing_supplier == supplier_id
                and existing_lot_number == lot_number
            ):
                print("\nDuplicate lot! Lot already exists.")
                return

            # Same supplier batch reference for same supplier
            if (
                existing_supplier == supplier_id
                and existing_supplier_lot == supplier_lot_no
                and existing_supplier_lot
            ):
                print(
                    "\nDuplicate supplier lot number! "
                    "This supplier batch already exists."
                )
                return

        # Generate unique system Lot ID
        lot_id = get_unique_lot_id(data)

        # Generate receiving timestamp
        received_at = datetime.now(timezone.utc).isoformat()

        # Create Lot object
        lot = Lot(lot_id, material, quantity)

        # Create complete lot record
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

        print("\n" + "=" * 55)
        print("          LOT CREATED SUCCESSFULLY")
        print("=" * 55)

        display_lot_details(lot_record)

    except ValueError as error:
        print("\nInvalid input:", error)

# VIEW LOTS

def view_lots(data):
    if not data["lots"]:
        print("\nNo lots available.")
        return

    print("\n" + "=" * 55)
    print("                 LOT INVENTORY")
    print("=" * 55)

    for lot in data["lots"]:
        display_lot_details(lot)

    print("\nTotal Lots:", len(data["lots"]))
    print("=" * 55)

# SEARCH LOT

def search_lot(data):
    if not data["lots"]:
        print("\nNo lots available.")
        return

    search_value = input(
        "\nEnter Lot ID, Item ID or Supplier Lot Number: "
    ).strip().upper()

    if not search_value:
        print("\nSearch value cannot be empty.")
        return

    matches = []

    for lot in data["lots"]:

        lot_id = str(lot.get("lot_id", "")).upper()
        item_id = str(lot.get("item_id", "")).upper()
        supplier_lot = str(
            lot.get("supplier_lot_no", "")
        ).upper()

        if search_value in (
            lot_id,
            item_id,
            supplier_lot
        ):
            matches.append(lot)

    if not matches:
        print("\nNo matching lot found.")
        return

    print("\nMatching Lots Found:", len(matches))

    for lot in matches:
        display_lot_details(lot)

# UPDATE QUANTITY

def update_quantity(data):
    print("\nDirect quantity updates are disabled.")
    print("Use Split, Merge or Production Consumption")
    print("to maintain quantity accuracy and genealogy history.")

# CREATE LOT RECORD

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


def record_genealogy(
    data,
    link_type,
    parent_id,
    child_id,
    quantity,
    reason
):
    data["genealogy_links"].append({
        "link_id": str(uuid.uuid4()),
        "link_type": link_type,
        "parent_lot_id": parent_id,
        "child_lot_id": child_id,
        "quantity": quantity,
        "reason": reason,
        "created_at": datetime.now(timezone.utc).isoformat()
    })

# SPLIT LOT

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
            raise ValueError(
                "A split must create at least two child lots."
            )

        children = []
        total_quantity = 0.0

        for index in range(child_count):
            print(f"\nChild Lot {index + 1}")

            lot_number = generate_child_lot_number(
                data, parent
            )

            print("Generated Child Lot Number:", lot_number)

            quantity = float(
                input("Enter Child Quantity: ")
            )

            if not math.isfinite(quantity) or quantity <= 0:
                raise ValueError(
                    "Child quantity must be a finite positive number."
                )

            children.append((lot_number, quantity))
            total_quantity += quantity

        if abs(
            total_quantity - float(parent["quantity"])
        ) > 1e-9:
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
                parent,
                quantity,
                lot_number,
                reason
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

        print("\n" + "=" * 75)
        print("                    LOT SPLIT SUCCESSFUL")
        print("=" * 75)

        print("Parent Lot ID :", parent["lot_id"])
        print("Split Reason  :", reason)

        print("-" * 75)

        print(
            "{:<5} {:<18} {:<20} {:<15}".format(
                "No.", "LOT NUMBER", "LOT ID", "QUANTITY"
            )
        )

        print("-" * 75)

        for index, child in enumerate(new_lots, start=1):
            quantity_display = "{} {}".format(
                child["quantity"],
                child["unit"]
            )

            print(
                "{:<5} {:<18} {:<20} {:<15}".format(
                    index,
                    child["lot_number"],
                    child["lot_id"],
                    quantity_display
                )
            )

        total_quantity = sum(
            child["quantity"] for child in new_lots
        )

        print("-" * 75)

        print(
            "{:<43} {:<15}".format(
                "TOTAL QUANTITY:",
                "{} {}".format(total_quantity, parent["unit"])
            )
        )

        print("=" * 75)

    except ValueError as error:
        print("Invalid input:", error)

# MERGING LOTS

def merge_lots(data):
    try:
        print("\n--- MERGE LOTS ---")

        lot_ids = input(
            "Enter Parent Lot IDs separated by commas: "
        ).strip().upper()

        parent_ids = [
            value.strip() for value in lot_ids.split(",")
        ]

        if (
            len(parent_ids) < 2
            or len(set(parent_ids)) != len(parent_ids)
        ):
            raise ValueError(
                "Enter at least two different Lot IDs."
            )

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
                raise ValueError(
                    "Parent lot master data is incomplete."
                )

        total_quantity = sum(
            float(parent["quantity"]) for parent in parents
        )

        if not math.isfinite(total_quantity):
            raise ValueError("Invalid total quantity.")

        lot_number = input(
            "Enter New Lot Number: "
        ).strip().upper()

        if not lot_number:
            raise ValueError("Lot number is mandatory.")

        reason = input("Enter Merge Reason: ").strip()

        if not reason:
            raise ValueError("Merge reason is mandatory.")

        # Use a common supplier when all parents share one.
        suppliers = {
            p["supplier_id"] for p in parents
        }

        new_supplier = (
            first["supplier_id"]
            if len(suppliers) == 1
            else "MULTIPLE"
        )

        duplicate = any(
            lot.get("item_id", "").upper()
            == first["item_id"].upper()
            and lot.get("supplier_id", "").upper()
            == new_supplier.upper()
            and lot.get("lot_number", "").upper()
            == lot_number
            for lot in data["lots"]
        )

        if duplicate:
            raise ValueError("Duplicate merged lot number.")

        child = {
            "lot_id": get_unique_lot_id(data),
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


# LOT MENU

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
