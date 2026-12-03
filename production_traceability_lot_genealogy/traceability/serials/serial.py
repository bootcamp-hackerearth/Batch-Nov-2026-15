"""Serial number model for finished goods traceability."""

from dataclasses import dataclass
from datetime import datetime

from traceability.serials.check_digit import validate_serial


@dataclass
class Serial:
    """Represent an individual serialized finished product."""

    serial_no: str
    item_id: int
    po_id: int
    produced_at: datetime
    status: str

    def __post_init__(self):
        """Validate serial information after object creation."""

        if not validate_serial(self.serial_no):
            raise ValueError("Invalid serial number or check digit")

        if self.item_id <= 0:
            raise ValueError("Item ID must be positive")

        if self.po_id <= 0:
            raise ValueError("Production order ID must be positive")

        if not isinstance(self.produced_at, datetime):
            raise TypeError("produced_at must be a datetime object")

        if not self.status.strip():
            raise ValueError("Serial status cannot be empty")