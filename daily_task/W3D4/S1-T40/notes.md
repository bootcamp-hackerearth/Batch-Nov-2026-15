# S1-T40 – Exceptions, Context Managers & Type Hints
## W3D4 – Foundation / Learning Task

## 1. Introduction to Exceptions

An **exception** is a runtime event that interrupts normal sequential execution when an invalid operation, missing resource, or business rule violation occurs (such as dividing by zero, reading a missing file, or consuming a lot placed on quality hold).

Instead of allowing the program to terminate abruptly with an unhandled traceback, Python provides structured exception handling (`try`, `except`, `else`, `finally`) and custom exception classes so applications can detect, classify, and recover from errors predictably.

### Why is exception handling used?

- Fault tolerance: prevents invalid input or transient I/O errors from crashing the entire process.
- Separation of concerns: keeps core business logic clean instead of cluttering every function call with manual error-code `if/else` checks.
- Expressive domain errors: custom exception classes communicate exact business rule violations (e.g., `LotOnHoldError`, `InvalidCheckDigitError`).
- Clean resource management: guarantees files, database sessions, and timers are cleaned up even when failures happen.

### Example

In MFG-CP-03, if an operator tries to issue a lot whose status is `"hold"`, the domain layer raises a specific exception rather than silently subtracting inventory or returning an ambiguous boolean.

## 2. The `try / except / else / finally` Block

Python's exception-handling block supports four distinct clauses, each with a specific responsibility:

```python
def safe_divide(numerator: float, denominator: float) -> float | None:
    try:
        # Keep ONLY the risky operation inside 'try'
        result = numerator / denominator
    except ZeroDivisionError:
        print("Error: Division by zero is not allowed.")
        return None
    except TypeError:
        print("Error: Inputs must be numbers.")
        return None
    else:
        # Runs ONLY when 'try' succeeds without raising any exception
        print("Calculation succeeded cleanly.")
        return result
    finally:
        # Runs ALWAYS (on success, handled exception, return, or unhandled crash)
        print("Audit: Division operation finished.")