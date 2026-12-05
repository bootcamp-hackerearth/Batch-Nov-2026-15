# W1D5 [Week 1, Day 5] — Project Lot & Hold Functions (`S1-T15` [Sprint 1, Task 15])

## How Functions & Comprehensions Power `MFG-CP-03` [Capstone Project #03]
- **Lot Creation (`traceability/lots/lot.py` — `F-01` [Feature 01] & `R-03` [Rule 03]):**
  - `create_lot()` checks that `qty > 0` and uses a comprehension check to block duplicate `(item_id, supplier_id, lot_number)` batches (`422` [Invalid Input]).
  - `get_available_lots()` uses a **list comprehension** to filter only `available` or `released` lots ready for production.
- **Hold & Release (`traceability/holds/hold.py` — `F-08` [Feature 08] & `R-02` [Rule 02]):**
  - `place_hold()` locks a suspect batch (`status = "hold"`) with a reason so production cannot consume it (`409` [Hold Conflict]).
  - `release_lot()` requires a valid `qa_approval_ref` [Quality Assurance Approval Code] before switching the batch back to `released`.