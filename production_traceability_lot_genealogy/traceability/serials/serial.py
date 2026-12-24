"""Serial number model for finished goods traceability."""

from dataclasses import dataclass
from datetime import datetime

from traceability.ids import is_non_empty_text
from traceability.serials.check_digit import validate_serial


@dataclass
class Serial:
    """Represent an individual serialized finished product."""

    serial_no: str
    item_id: str
    po_id: str
    produced_at: datetime
    status: str

    def __post_init__(self) -> None:
        if not validate_serial(self.serial_no):
            raise ValueError("Invalid serial number or check digit")

        if not is_non_empty_text(self.item_id, 64):
            raise ValueError("Item ID must be a non-empty string (max 64 chars)")
        self.item_id = self.item_id.strip()

        if not is_non_empty_text(self.po_id, 64):
            raise ValueError("Production order ID must be a non-empty string (max 64 chars)")
        self.po_id = self.po_id.strip()

        if not isinstance(self.produced_at, datetime):
            raise TypeError("produced_at must be a datetime object")

        if not self.status.strip():
            raise ValueError("Serial status cannot be empty")