# F-04 [Feature 04: Lot Merge] & R-04 [Rule 04: Merge Only Same Item and Same Supplier]

def merge_lots(source_lots, new_lot_id, lots_by_id=None):
    # Reject duplicate target lot ID before mutating source lots
    if (lots_by_id is not None and new_lot_id in lots_by_id) or any(
        lot["lot_id"] == new_lot_id for lot in source_lots
    ):
        raise ValueError(f"Rejected (409 [Duplicate Lot]): Lot {new_lot_id} already exists")

    if len(source_lots) < 2:
        raise ValueError("Rejected (422 [Invalid Input]): Need at least 2 lots to merge")

    # Block merging the exact same lot with itself
    if len({lot["lot_id"] for lot in source_lots}) != len(source_lots):
        raise ValueError("Rejected (422 [Invalid Input]): Source lots must be distinct")

    # Block merge if any lot is on hold (R-02 [Rule 02: Hold Block])
    if any(lot.get("status") == "hold" for lot in source_lots):
        raise ValueError("Blocked (409 [Hold Conflict]): Cannot merge a lot on hold")

    # Block merge if any lot is already consumed or has zero quantity
    if any(lot.get("status") == "consumed" or float(lot.get("qty", 0.0)) <= 0 for lot in source_lots):
        raise ValueError("Rejected (422 [Invalid Input]): Cannot merge consumed or zero-quantity lots")

    # Set of (item_id, supplier_id) tuples ensures all lots match (R-04 [Rule 04])
    item_supplier_pairs = {(lot["item_id"], lot.get("supplier_id")) for lot in source_lots}
    if len(item_supplier_pairs) != 1:
        raise ValueError("Rejected (422 [Invalid Input]): Lots must share the same item and supplier")

    item_id, supplier_id = next(iter(item_supplier_pairs))  # unpack tuple
    total_qty = sum(lot["qty"] for lot in source_lots)

    merged_lot = {
        "lot_id": new_lot_id,
        "item_id": item_id,
        "supplier_id": supplier_id,
        "qty": float(total_qty),
        "status": "available",
    }

    genealogy_links = []
    for lot in source_lots:
        genealogy_links.append({
            "type": "merge",
            "parent_lot_id": lot["lot_id"],
            "child_lot_id": new_lot_id,
            "qty": float(lot["qty"]),
        })
        lot["qty"] = 0.0
        lot["status"] = "consumed"

    return merged_lot, genealogy_links


if __name__ == "__main__":
    lot_a = {"lot_id": "LOT-010", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 30.0, "status": "available"}
    lot_b = {"lot_id": "LOT-011", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 45.0, "status": "available"}

    combined, links = merge_lots([lot_a, lot_b], "LOT-012")
    print("Merged lot:", combined)
    print("Merge links:", links)