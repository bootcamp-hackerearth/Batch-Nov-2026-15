
"""Production material consumption model."""
from traceability.trace.genealogy_link import GenealogyLink
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Consumption:
    """Record material consumed by a production order."""

    production_order: int
    operation_seq: int
    lot_id: int
    qty_used: float
    consumed_at: datetime

    def __post_init__(self):
        """Validate consumption details after object creation."""

        if self.production_order <= 0:
            raise ValueError("Production order ID must be positive")

        if self.operation_seq <= 0:
            raise ValueError("Operation sequence must be positive")

        if self.lot_id <= 0:
            raise ValueError("Lot ID must be positive")

        if self.qty_used <= 0:
            raise ValueError("Consumed quantity must be positive")

        if not isinstance(self.consumed_at, datetime):
            raise TypeError("consumed_at must be a datetime object")


    def to_genealogy_link(self, link_id: int) -> GenealogyLink:
        """Convert this consumption record into a genealogy link."""

        if link_id <= 0:
            raise ValueError("Link ID must be positive")

        return GenealogyLink(
            link_id=link_id,
            link_type="CONSUMPTION",
            parent_lot_id=self.lot_id,
            child_lot_id=None,
            po_id=self.production_order,
            operation_seq=self.operation_seq,
            serial_no=None,
            qty=self.qty_used,
            created_at=self.consumed_at,
        )
