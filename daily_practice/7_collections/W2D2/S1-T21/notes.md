# W2D2 [Week 2, Day 2] — Project Consumption & Shipment Notes (`S1-T21` [Sprint 1, Task 21])

## How Dictionaries Power `F-03` [Feature 03: Consumption] & `F-05` [Feature 05: Shipments]
- **Fast Dictionary Lookups (`lots_by_id.get(lot_id)`):** Stores lots inside a `dict` keyed by `lot_id` so consumption and shipping look up any batch immediately without looping through a list.
- **Lot Consumption (`traceability/production/consume.py` — `F-03` [Feature 03]):**
  - Blocks held lots (`status == "hold"`, `R-02` [Rule 02: Hold Block], `409` [Hold Conflict]) and prevents over-consuming stock (`R-05` [Rule 05: No Negative Inventory], `422` [Invalid Input]).
  - Deducts `used_qty` and returns a `"consume"` genealogy link tied to `po_id` [Production Order ID].
- **Customer Shipments (`traceability/shipments/ship.py` — `F-05` [Feature 05]):**
  - Blocks held lots (`R-02` [Rule 02]) and checks stock (`R-06` [Rule 06: Ship Only Available Stock]).
  - Saves each shipment inside `shipments_by_id[ship_id]` for quick customer recall lookups later.