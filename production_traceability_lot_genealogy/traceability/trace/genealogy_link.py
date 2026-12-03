
"""Genealogy link model for manufacturing traceability."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class GenealogyLink:
    """Represent a relationship between manufacturing entities."""

    link_id: int
    link_type: str
    parent_lot_id: Optional[int]
    child_lot_id: Optional[int]
    po_id: Optional[int]
    operation_seq: int
    serial_no: Optional[str]
    qty: float
    created_at: datetime
