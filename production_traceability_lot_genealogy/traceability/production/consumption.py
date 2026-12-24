"""Production material consumption model and service logic (F-03, R-02)."""

from dataclasses import dataclass
from datetime import datetime
from math import isclose
from typing import Optional

from traceability.ids import is_non_empty_text, new_uuid, normalize_uuid
from traceability.lots.lot import Lot
from traceability.trace.genealogy_link import GenealogyLink


@dataclass
class Consumption:
    """Record material consumed by a production order."""

    production_order: str
    operation_seq: Optional[int]
    lot_id: str
    qty_used: float
    consumed_at: datetime

    def __post_init__(self) -> None:
        if not is_non_empty_text(self.production_order, 64):
            raise ValueError("Production order ID must be a non-empty string (max 64 chars)")
        self.production_order = self.production_order.strip()

        if self.operation_seq is not None:
            if isinstance(self.operation_seq, bool) or not isinstance(self.operation_seq, int) or self.operation_seq <= 0:
                raise ValueError("Operation sequence must be a positive integer or None")

        self.lot_id = normalize_uuid(self.lot_id, "lot_id")

        if self.qty_used <= 0:
            raise ValueError("Consumed quantity must be positive")

        if not isinstance(self.consumed_at, datetime):
            raise TypeError("consumed_at must be a datetime object")

    def to_genealogy_link(self, link_id: Optional[str] = None) -> GenealogyLink:
        """Convert this consumption record into a genealogy link."""
        resolved_link_id = normalize_uuid(link_id, "link_id") if link_id is not None else new_uuid()
        return GenealogyLink(
            link_id=resolved_link_id,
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
    production_order: str,
    operation_seq: Optional[int],
    qty_used: float,
    consumed_at: datetime,
    link_id: Optional[str] = None,
) -> tuple[Consumption, GenealogyLink]:
    """Consume quantity from an available/released lot (F-03, R-02, T-03)."""
    if lot.status.lower() == "hold":
        raise ValueError(f"Lot {lot.lot_id} is on hold and cannot be consumed")

    if lot.status.lower() == "consumed" or lot.quantity <= 0:
        raise ValueError(f"Lot {lot.lot_id} has no remaining quantity to consume")

    if qty_used > lot.quantity and not isclose(qty_used, lot.quantity, rel_tol=0, abs_tol=1e-9):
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
    if isclose(lot.quantity, 0.0, rel_tol=0, abs_tol=1e-9):
        lot.quantity = 0.0
        lot.status = "consumed"

    return record, link