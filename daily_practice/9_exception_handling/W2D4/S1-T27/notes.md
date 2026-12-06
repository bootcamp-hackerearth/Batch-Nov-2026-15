# W2D4 — Project Custom Exceptions Notes (`S1-T27`)

## How `traceability/errors.py` Enforces `MFG-CP-03` Rules
- **Base Domain Exception (`TraceabilityError(Exception)`):** Inherits from Python's built-in `Exception` class so callers can catch all project-specific errors separately from system errors.
- **`HoldConflictError` (`409`):** Raised when any workflow attempts to split, merge, consume, or ship a lot whose status is `hold` (`R-02`).
- **`ValidationError` (`422`):** Raised when input values break business rules—such as negative quantities (`R-05`), unequal split sums (`R-01`), duplicate `(item_id, supplier_id, lot_number)` records (`R-03`), or mismatched merge lots (`R-04`).
- **`NotFoundError` (`404`):** Raised when a requested `lot_id` or `ship_id` is missing from storage.