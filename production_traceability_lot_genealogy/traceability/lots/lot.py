"""Lot master model for production traceability."""

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional


@dataclass
class Lot:
    """Represent a material or product lot."""

    lot_id: int
    item_id: int
    lot_number: str
    quantity: float
    unit: str
    status: str
    supplier_id: Optional[int]
    supplier_lot_no: Optional[str]
    received_at: datetime

    def __post_init__(self):
        """Validate lot information after object creation."""

        if self.lot_id <= 0:
            raise ValueError("Lot ID must be positive")

        if self.item_id <= 0:
            raise ValueError("Item ID must be positive")

        if not self.lot_number.strip():
            raise ValueError("Lot number cannot be empty")

        if self.quantity < 0:
            raise ValueError("Lot quantity cannot be negative")

        if not self.unit.strip():
            raise ValueError("Unit cannot be empty")

        allowed_statuses = {
            "available",
            "hold",
            "released",
            "consumed",
        }

        if self.status.lower() not in allowed_statuses:
            raise ValueError("Invalid lot status")

        if not isinstance(self.received_at, datetime):
            raise TypeError("received_at must be a datetime object")


def validate_unique_lot_number(new_lot: Lot, existing_lots: Iterable[Lot]) -> None:
    """Enforce R-03: lot_number must be unique per (item_id, supplier_id)."""
    normalized_number = new_lot.lot_number.strip()
    for existing in existing_lots:
        if existing.lot_id == new_lot.lot_id:
            continue
        if (
            existing.item_id == new_lot.item_id
            and existing.supplier_id == new_lot.supplier_id
            and existing.lot_number.strip() == normalized_number
        ):
            raise ValueError(
                f"Duplicate lot_number '{normalized_number}' for item {new_lot.item_id} "
                f"and supplier {new_lot.supplier_id}"
            )