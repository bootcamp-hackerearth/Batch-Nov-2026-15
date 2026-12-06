# W2D2 [Week 2, Day 2] — Dictionaries & Collections Revision Notes (`S1-T19` [Sprint 1, Task 19])

## 1. Dictionaries (`dict` — Key-Value Pairs)
- **Syntax:** `lot = {"lot_id": "LOT-001", "qty": 100.0, "status": "available"}`
- **Safe Lookup:** `lot.get("hold_reason", "None")` returns a fallback value instead of crashing with `KeyError`.
- **Looping Over Dicts:**
  - `for k in lot:` loops over keys.
  - `for v in lot.values():` loops over values.
  - `for k, v in lot.items():` loops over `(key, value)` pairs together.
- **Updating & Removing:** `lot["qty"] = 80.0`, `lot.update({"status": "released"})`, `lot.pop("hold_reason", None)`.
- **Nested Dictionaries:** Storing dictionaries inside another dictionary using a fast lookup key (e.g., `lots_by_id["LOT-001"]["qty"]`).

## 2. `collections` Module Helpers
- **`Counter(items)`:** Automatically counts how many times each item appears (e.g., counting lots per status).
- **`defaultdict(list)`:** Automatically creates an empty `list` (or `int`) when accessing a new key for the first time, avoiding manual `if key not in dict:` checks.

## 3. Project Connection (`MFG-CP-03` [Capstone Project #03])
- **`F-03` [Feature 03: Component Lot Consumption] & `F-05` [Feature 05: Customer Shipment Linking]:**
  - Stores lots and shipments in dictionaries keyed by `lot_id` or `ship_id` for instant `O(1)` lookup and quantity updates.