# W2D1 [Week 2, Day 1] — Lists, Tuples & Sets Revision Notes (`S1-T16` [Sprint 1, Task 16])

## 1. Lists (`list` — Ordered & Changeable)
- **Syntax:** `lots = ["LOT-01", "LOT-02", "LOT-03"]`
- **Key Features:** Keeps insertion order, allows duplicates, and can be edited (`mutable`).
- **Common Methods:**
  - `.append(x)` adds to the end; `.insert(i, x)` adds at index `i`.
  - `.remove(x)` deletes by value; `.pop()` removes and returns the last item.
  - `.sort()` sorts in place; `sum(nums)` adds all numbers in a list.

## 2. Tuples (`tuple` — Ordered & Fixed)
- **Syntax:** `allowed_states = ("available", "hold", "released", "consumed")`
- **Key Features:** Keeps order and allows duplicates, **cannot** be changed after creation (`immutable`).
- **Packing & Unpacking:** `item_id, qty = ("STEEL-01", 100.0)` splits values into variables cleanly.
- **When to Use:** Fixed configuration constants or returning multiple values from a function.

## 3. Sets (`set` — Unordered & Unique Only)
- **Syntax:** `unique_suppliers = {"SUP-A", "SUP-B"}` (empty set must use `set()`, not `{}`).
- **Key Features:** Automatically removes duplicates and gives fast membership checks (`x in my_set`).
- **Set Math:**
  - Union (`a | b`): All unique items from both sets.
  - Intersection (`a & b`): Items common to both sets.
  - Difference (`a - b`): Items in `a` that are not in `b`.

## 4. Project Connection (`MFG-CP-03` [Capstone Project #03])
- **`F-04` [Feature 04: Lot Splits & Merges]:**
  - Uses a `list` of child quantities with `sum()` to verify `R-01` [Rule 01: Split Conservation — child parts must equal parent quantity].
  - Uses a `set` of `(item_id, supplier_id)` tuples to verify `R-04` [Rule 04: Merge Compatibility — merged lots must share the exact same item and supplier].