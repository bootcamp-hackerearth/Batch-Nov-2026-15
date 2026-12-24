"""Lot master model for production traceability."""

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional

from traceability.ids import is_non_empty_text, normalize_uuid


@dataclass
class Lot:
    """Represent a material or product lot."""

    lot_id: str
    item_id: str
    lot_number: str
    quantity: float
    unit: str
    status: str
    supplier_id: Optional[str]
    supplier_lot_no: Optional[str]
    received_at: datetime

    def __post_init__(self) -> None:
        self.lot_id = normalize_uuid(self.lot_id, "lot_id")

        if not is_non_empty_text(self.item_id, 64):
            raise ValueError("Item ID must be a non-empty string (max 64 chars)")
        self.item_id = self.item_id.strip()

        if not is_non_empty_text(self.lot_number, 64):
            raise ValueError("Lot number cannot be empty")
        self.lot_number = self.lot_number.strip()

        if self.quantity < 0:
            raise ValueError("Lot quantity cannot be negative")

        if not is_non_empty_text(self.unit, 16):
            raise ValueError("Unit cannot be empty")
        self.unit = self.unit.strip()

        if self.supplier_id is not None:
            if not is_non_empty_text(self.supplier_id, 64):
                raise ValueError("Supplier ID must be null or a non-empty string (max 64 chars)")
            self.supplier_id = self.supplier_id.strip()

        allowed_statuses = {"available", "hold", "released", "consumed"}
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