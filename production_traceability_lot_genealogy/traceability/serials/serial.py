"""Serial model for finished-goods traceability."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Serial:
    """Represent an individual finished-goods serial."""

    serial_no: str
    item_id: int
    po_id: int
    produced_at: datetime
    status: str
