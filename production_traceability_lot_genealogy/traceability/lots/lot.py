from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Lot:
    """Represent a lot of components or finished goods."""

    lot_id: int
    item_id: int
    lot_number: str
    quantity: float
    unit: str
    status: str
    supplier_id: Optional[int]
    supplier_lot_no: Optional[str]
    received_at: datetime
