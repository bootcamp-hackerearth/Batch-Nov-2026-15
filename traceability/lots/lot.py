# F-01 [Feature 01: Lot Master Creation] & R-03 [Rule 03: Unique Lot per Item + Supplier]

def create_lot(lots, item_id, supplier_id, lot_number, qty):
    # Quantity must be greater than zero
    if qty <= 0:
        raise ValueError("Rejected (422): Lot quantity must be greater than 0")

    # Check if the same item + supplier + lot_number already exists (R-03)
    exists = any(
        lot["item_id"] == item_id
        and lot["supplier_id"] == supplier_id
        and lot["lot_number"] == lot_number
        for lot in lots
    )
    if exists:
        raise ValueError(f"Rejected (422): Duplicate lot {lot_number} for {item_id}")

    new_lot = {
        "lot_id": f"LOT-{len(lots) + 1:03d}",  # e.g., LOT-001
        "item_id": item_id,
        "supplier_id": supplier_id,
        "lot_number": lot_number,
        "qty": float(qty),
        "status": "available",  # default state at goods receipt
    }
    lots.append(new_lot)
    return new_lot


def get_available_lots(lots):
    # List comprehension: keep only lots that are not on hold or empty
    return [lot for lot in lots if lot["status"] in ("available", "released")]


if __name__ == "__main__":
    store_lots = []
    create_lot(store_lots, "STEEL-01", "SUP-A", "BATCH-101", 100)
    create_lot(store_lots, "COPPER-02", "SUP-B", "BATCH-202", 50)
    print("All lots:", store_lots)
    print("Usable lots:", get_available_lots(store_lots))