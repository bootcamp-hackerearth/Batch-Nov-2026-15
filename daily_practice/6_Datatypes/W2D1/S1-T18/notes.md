# W2D1 [Week 2, Day 1] — Project Lot Split & Merge Notes (`S1-T18` [Sprint 1, Task 18])

## How Lists, Tuples & Sets Power `F-04` [Feature 04: Lot Splits & Merges]
- **Lot Split (`traceability/lots/split.py` — `R-01` [Rule 01: Split Conservation]):**
  - Accepts a `list` of child quantities (such as `[60.0, 40.0]`) and checks `sum(child_quantities) == parent_lot["qty"]` (`T-01` [Test Case 01: Valid Split] vs `T-02` [Test Case 02: Invalid Split]).
  - Blocks splitting if `status == "hold"` (`R-02` [Rule 02: Hold Block], `409` [Hold Conflict]) and returns a `tuple` of `(child_lots, genealogy_links)`.
- **Lot Merge (`traceability/lots/merge.py` — `R-04` [Rule 04: Merge Compatibility]):**
  - Uses a `set` of `(item_id, supplier_id)` **tuples** (`{(lot["item_id"], lot["supplier_id"]) for lot in source_lots}`).
  - If `len(item_supplier_pairs) != 1`, the merge is rejected (`422` [Invalid Input]) because lots from different items or suppliers cannot be combined.