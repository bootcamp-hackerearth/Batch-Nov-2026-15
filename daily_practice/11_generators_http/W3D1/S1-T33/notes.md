# W3D1 — Project Recursive Trace & Recall Notes (`S1-T33`)

## How Generators (`yield` & `yield from`) Power `F-06` & `F-07`
- **Recursive Backward Trace (`traceability/trace/backward.py` — `F-06`):** Starts from a finished lot (`FIN-501`), walks upward through `child_lot_id -> parent_lot_id` links using `yield` and `yield from`, and yields every upstream sub-assembly and raw material batch.
- **Recursive Forward Trace (`traceability/trace/forward.py` — `F-06`):** Starts from a raw material or intermediate lot (`LOT-001`), walks downward through `parent_lot_id -> child_lot_id` links, and yields every downstream split, merge, and finished batch.
- **Cycle Guard (`visited` set):** Tracks already-visited `lot_id` values so recursive generator traversal never loops infinitely.
- **Impacted Customer Recall (`traceability/trace/recall.py` — `F-07`):** Collects all downstream lots from `trace_forward()`, matches them against `shipments_by_id`, and returns affected lots, shipments, and unique customer IDs.