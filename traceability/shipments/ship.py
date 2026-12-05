# F-05 [Feature 05: Customer Shipment Linking]
# R-02 [Rule 02: Hold Block] & R-06 [Rule 06: Ship Only Available Stock]

def create_shipment(shipments_by_id, lots_by_id, ship_id, customer_id, lot_id, ship_qty):
    # Reject duplicate shipment IDs before touching inventory
    if ship_id in shipments_by_id:
        raise ValueError(f"Rejected (409 [Duplicate Shipment]): Shipment {ship_id} already exists")

    # Look up finished lot in dictionary
    lot = lots_by_id.get(lot_id)
    if lot is None:
        raise ValueError(f"Rejected (404 [Not Found]): Lot {lot_id} not found")

    # Block shipment if lot is on hold (R-02 [Rule 02: Hold Block])
    if lot["status"] == "hold":
        raise ValueError("Blocked (409 [Hold Conflict]): Cannot ship a lot on hold")

    # Check available quantity (R-06 [Rule 06: Ship Only Available Stock])
    if ship_qty <= 0 or ship_qty > lot["qty"]:
        raise ValueError("Rejected (422 [Invalid Input]): Not enough stock to ship")

    # Deduct shipped quantity from finished lot
    lot["qty"] = lot["qty"] - float(ship_qty)
    if lot["qty"] == 0:
        lot["status"] = "consumed"

    # Save shipment record in dictionary keyed by ship_id
    shipment = {
        "ship_id": ship_id,          # str: unique shipment ID
        "customer_id": customer_id,  # str: customer code
        "lot_id": lot_id,            # str: finished lot being shipped
        "qty": float(ship_qty),      # float: shipped units
    }
    shipments_by_id[ship_id] = shipment
    return shipment


if __name__ == "__main__":
    lots = {"FIN-501": {"lot_id": "FIN-501", "qty": 50.0, "status": "available"}}
    shipments = {}  # dict: stores all customer shipments by ship_id

    record = create_shipment(shipments, lots, "SHIP-01", "CUST-ACME", "FIN-501", 20.0)
    print("Shipment saved:", record)
    print("Remaining finished lot:", lots["FIN-501"])