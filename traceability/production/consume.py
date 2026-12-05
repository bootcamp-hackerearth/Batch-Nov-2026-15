# F-03 [Feature 03: Component Lot Consumption]
# R-02 [Rule 02: Hold Block] & R-05 [Rule 05: No Negative Stock]

def consume_lot(lots_by_id, component_lot_id, finished_lot_id, used_qty, po_id):
    # Look up lot in dictionary using .get() to avoid KeyError
    lot = lots_by_id.get(component_lot_id)
    if lot is None:
        raise ValueError(f"Rejected (404 [Not Found]): Lot {component_lot_id} not found")

    # Block consumption if lot is on hold (R-02 [Rule 02: Hold Block])
    if lot["status"] == "hold":
        raise ValueError("Blocked (409 [Hold Conflict]): Cannot consume a lot on hold")

    # Quantity must be positive and within available stock (R-05 [Rule 05])
    if used_qty <= 0 or used_qty > lot["qty"]:
        raise ValueError("Rejected (422 [Invalid Input]): Invalid consumption quantity")

    # Deduct used quantity and update status if stock reaches 0
    lot["qty"] = lot["qty"] - float(used_qty)
    if lot["qty"] == 0:
        lot["status"] = "consumed"

    # Return genealogy link connecting component lot to finished lot
    return {
        "type": "consume",
        "parent_lot_id": component_lot_id,
        "child_lot_id": finished_lot_id,
        "qty": float(used_qty),
        "po_id": po_id,  # str: Production Order ID (factory job ticket)
    }


if __name__ == "__main__":
    # Dictionary keyed by lot_id for fast lookup
    lots = {
        "LOT-001": {"lot_id": "LOT-001", "item_id": "STEEL-01", "qty": 100.0, "status": "available"}
    }
    link = consume_lot(lots, "LOT-001", "FIN-501", 40.0, "PO-2026-01")
    print("Updated lot:", lots["LOT-001"])
    print("Consume link:", link)