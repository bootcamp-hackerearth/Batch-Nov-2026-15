from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from traceability.ids import is_non_empty_text


@dataclass
class ProductionOrder:
    """Represent an order to manufacture a product."""

    po_id: str
    item_id: str
    qty_planned: float
    qty_good: float
    started_at: Optional[datetime]
    finished_at: Optional[datetime]

    def __post_init__(self) -> None:
        if not is_non_empty_text(self.po_id, 64):
            raise ValueError("Production order ID must be a non-empty string (max 64 chars)")
        self.po_id = self.po_id.strip()

        if not is_non_empty_text(self.item_id, 64):
            raise ValueError("Item ID must be a non-empty string (max 64 chars)")
        self.item_id = self.item_id.strip()