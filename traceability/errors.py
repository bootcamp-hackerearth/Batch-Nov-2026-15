# MFG-CP-03 Domain Exception Hierarchy (404, 409, 422)


class TraceabilityError(Exception):
    """Base exception for all MFG-CP-03 traceability rule failures."""

    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


class NotFoundError(TraceabilityError):
    """Raised when a lot, serial, or shipment ID does not exist (404)."""

    def __init__(self, message):
        super().__init__(message, status_code=404)


class HoldConflictError(TraceabilityError):
    """Raised when an operation targets a lot currently on hold (409, R-02)."""

    def __init__(self, message):
        super().__init__(message, status_code=409)


class ValidationError(TraceabilityError):
    """Raised when input values violate quantity, uniqueness, or format rules (422)."""

    def __init__(self, message):
        super().__init__(message, status_code=422)


if __name__ == "__main__":
    sample_lot = {"lot_id": "LOT-001", "status": "hold"}

    try:
        if sample_lot["status"] == "hold":
            err = HoldConflictError(f"Lot {sample_lot['lot_id']} is blocked on hold")
            err.add_note("Rule R-02: Release lot with QA approval before processing.")
            raise err
    except TraceabilityError as exc:
        print(f"Caught {type(exc).__name__} ({exc.status_code}): {exc}")
        print("Notes:", getattr(exc, "__notes__", []))