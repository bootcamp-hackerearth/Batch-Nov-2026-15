# W2D4 — Exception Handling Revision Notes (`S1-T25`)

## 1. The `try / except / else / finally` Flow
- **`try:`** Runs code that might fail at runtime.
- **`except SpecificError as e:`** Catches a specific error type (such as `ValueError`, `KeyError`, `ZeroDivisionError`, or `FileNotFoundError`) so the program handles it cleanly instead of crashing. Avoid bare `except:` blocks because they hide real bugs.
- **`else:`** Runs only if the `try` block succeeded with zero exceptions.
- **`finally:`** Always runs at the end—whether an error happened or not—making it ideal for cleanup actions like closing files or connections.

## 2. Raising & Defining Custom Exceptions
- **`raise`:** Manually triggers an error when a business rule fails (for example, `raise ValueError("Qty must be > 0")`).
- **Custom Exception Class:** Inherits from Python's built-in `Exception` class (`class HoldConflictError(Exception):`) so callers can catch specific domain failures separately from unexpected bugs.
- **Exception Chaining (`raise NewError(...) from err`):** Preserves the original root error in `__cause__` when translating a low-level error into a custom domain error.

## 3. Project Connection (`MFG-CP-03`)
- Replaces generic `ValueError` checks with dedicated domain exceptions inside `traceability/errors.py`:
  - **`HoldConflictError` (`409`):** Raised when an operation attempts to split, merge, consume, or ship a lot currently on `hold` (`R-02`).
  - **`ValidationError` (`422`):** Raised for invalid quantities, duplicate lots (`R-03`), or mismatched merge items/suppliers (`R-04`).