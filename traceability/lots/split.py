# F-04 [Feature 04: Lot Split] & R-01 [Rule 01: Child Quantities Must Equal Parent Quantity]
from decimal import Decimal


def split_lot(parent_lot, child_quantities):
    # Block held lots from splitting (R-02 [Rule 02: Hold Block])
    if parent_lot["status"] == "hold":
        raise ValueError("Blocked (409 [Hold Conflict]): Cannot split a lot on hold")

    # Need at least 2 positive child quantities (T-02 [Test Case 02: Reject Bad Split])
    if len(child_quantities) < 2 or any(Decimal(str(q)) <= 0 for q in child_quantities):
        raise ValueError("Rejected (422 [Invalid Input]): Split parts must be positive")

    # Sum of child list must equal parent quantity using exact Decimal math (R-01 [Rule 01: Split Conservation])
    total_children = sum(Decimal(str(q)) for q in child_quantities)
    parent_qty = Decimal(str(parent_lot["qty"]))
    if total_children != parent_qty:
        raise ValueError(
            f"Rejected (422 [Invalid Input]): {total_children} != {parent_qty}"
        )

    child_lots = []
    genealogy_links = []

    for index, qty in enumerate(child_quantities, start=1):
        child_id = f"{parent_lot['lot_id']}-S{index}"
        child_lots.append({
            "lot_id": child_id,
            "item_id": parent_lot["item_id"],
            "supplier_id": parent_lot["supplier_id"],
            "qty": float(qty),
            "status": "available",
        })
        genealogy_links.append({
            "type": "split",
            "parent_lot_id": parent_lot["lot_id"],
            "child_lot_id": child_id,
            "qty": float(qty),
        })

    parent_lot["qty"] = 0.0
    parent_lot["status"] = "consumed"
    return child_lots, genealogy_links


if __name__ == "__main__":
    parent = {"lot_id": "LOT-001", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 100.0, "status": "available"}
    children, links = split_lot(parent, [60.0, 40.0])  # T-01 [Test Case 01: Valid 60/40 Split]
    print("Child lots:", children)
    print("Split links:", links)