# W1D3 — Python Basics Revision Notes (`S1-T07`)

## 1. Core Data Types & Variables
- `int`: Whole numbers like `operation_seq = 10` or `recall_max_depth = 20`.
- `float`: Decimal quantities like `available_qty = 100.5`.
- `str`: Text identifiers like `lot_number = "LOT-STEEL-01"`, `po_id = "PO-501"`, `status = "available"`.
- `bool`: True/False flags like `is_on_hold = False`.
- `None`: Optional or empty fields like `supplier_id = None` for internal finished lots.

## 2. Type Casting, Operators & Strings
- **Casting:** `int("10")`, `float("45.5")`, `str(501)` convert raw input strings into numbers or text.
- **Operators:**
  - Arithmetic: `+`, `-`, `*`, `/`, `//`, `%` (modulo — used in `F-02` serial check digit), `**`.
  - Comparison & Logical: `==`, `!=`, `<`, `>`, `<=`, `>=`, `and`, `or`, `not`.
  - Membership & Identity: `in`, `not in`, `is None`, `is not None`.
- **Strings:** Slicing (`"PROD-20261202-000001-5"[:4]` -> `"PROD"`) and `f-strings` (`f"{lot_number}: {available_qty} kg"`).

## 3. Conditionals (`if / elif / else`)
- Enforce business rules before updating records:
  - Block consumption or shipment when `status == "hold"` (`R-02`).
  - Reject lot splits when `part_a + part_b != parent_qty` (`R-01`).