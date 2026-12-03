from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ProductionOrder:
    """Represent an order to manufacture a product."""

    po_id: int
    item_id: int
    qty_planned: float
    qty_good: float
    started_at: Optional[datetime]
    finished_at: Optional[datetime]