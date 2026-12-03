"""Production material consumption model and service logic (F-03, R-02)."""

from dataclasses import dataclass
from datetime import datetime

from traceability.lots.lot import Lot
from traceability.trace.genealogy_link import GenealogyLink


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


def consume_lot(
    lot: Lot,
    production_order: int,
    operation_seq: int,
    qty_used: float,
    consumed_at: datetime,
    link_id: int,
) -> tuple[Consumption, GenealogyLink]:
    """Consume quantity from an available/released lot (F-03, R-02, T-03)."""
    if lot.status.lower() == "hold":
        raise ValueError(f"Lot {lot.lot_id} is on hold and cannot be consumed")

    if lot.status.lower() == "consumed" or lot.quantity <= 0:
        raise ValueError(f"Lot {lot.lot_id} has no remaining quantity to consume")

    if qty_used > lot.quantity:
        raise ValueError(
            f"Requested consumption ({qty_used}) exceeds available lot quantity ({lot.quantity})"
        )

    record = Consumption(
        production_order=production_order,
        operation_seq=operation_seq,
        lot_id=lot.lot_id,
        qty_used=qty_used,
        consumed_at=consumed_at,
    )
    link = record.to_genealogy_link(link_id=link_id)

    lot.quantity -= qty_used
    if lot.quantity == 0:
        lot.status = "consumed"

    return record, link