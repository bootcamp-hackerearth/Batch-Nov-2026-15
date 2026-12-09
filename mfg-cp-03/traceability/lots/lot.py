"""F-01 Lot master (R-03)."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from ..errors import ValidationError
from ..models import Lot, LotStatus
from ..validation import clean_text, to_quantity


def create_lot(store, *, item_id, lot_number, quantity, unit, supplier_id=None,
               supplier_lot_no=None, received_at: Optional[datetime] = None) -> Lot:
    """Goods receipt. 422 if lot_number already exists for the item and supplier."""
    lot = Lot(
        lot_id=store.new_id(),
        item_id=clean_text(item_id, "item_id"),
        lot_number=clean_text(lot_number, "lot_number"),
        quantity=to_quantity(quantity, "quantity"),
        unit=clean_text(unit, "unit"),
        status=LotStatus.AVAILABLE,
        supplier_id=clean_text(supplier_id, "supplier_id", required=False),
        supplier_lot_no=clean_text(supplier_lot_no, "supplier_lot_no", required=False),
        received_at=received_at or store.now(),
    )
    return store.add_lot(lot)


def get_lot(store, lot_id: str) -> Lot:
    return store.get_lot(lot_id)


def find_lots_by_number(store, lot_number: str) -> list[Lot]:
    return store.lots_by_number(clean_text(lot_number, "lot_number"))


def mark_depleted_if_empty(lot: Lot) -> None:
    """available/released -> consumed when quantity reaches zero (TDD section 16)."""
    if lot.quantity == 0:
        lot.status = LotStatus.CONSUMED
