# S1-T26 — Exception Handling Lab Notes

- **`try_except.py`:** Catches specific `ValueError` and `ZeroDivisionError` exceptions instead of letting the script crash.
- **`else_finally.py`:** Shows how `else` runs only on success while `finally` executes unconditionally for cleanup.
- **`raise_error.py`:** Uses `raise ValueError(...)` to fail fast when an input value is zero or negative.
- **`custom_exception.py`:** Defines a domain-specific `StockLimitError(Exception)` carrying an HTTP-style error code.
- **`chaining.py`:** Uses `raise ... from err` to wrap a low-level `ValueError` inside a custom exception while preserving `__cause__`.