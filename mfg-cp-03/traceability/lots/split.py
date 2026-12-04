"""F-04 split (R-01). The parent is fully distributed: quantity 0, status consumed."""
from __future__ import annotations

from decimal import Decimal
from typing import Any, Mapping, Sequence

from ..errors import ConflictError, ValidationError
from ..holds.hold import ensure_not_on_hold
from ..models import GenealogyLink, Lot, LotStatus, LinkType
from ..validation import clean_text, to_quantity
from .lot import mark_depleted_if_empty


def split_lot(store, lot_id: str, parts: Sequence[Mapping[str, Any]]) -> list[Lot]:
    lot = store.get_lot(lot_id)

    if not isinstance(parts, (list, tuple)) or len(parts) < 2:
        raise ValidationError("a split needs at least two parts")
    quantities, numbers = [], []
    for i, part in enumerate(parts, start=1):
        if not isinstance(part, Mapping):
            raise ValidationError(f"part {i} must be an object with a quantity")
        quantities.append(to_quantity(part.get("quantity"), f"parts[{i}].quantity"))
        numbers.append(clean_text(part.get("lot_number"), f"parts[{i}].lot_number", required=False)
                       or f"{lot.lot_number}-{i}")

    ensure_not_on_hold(lot, "split")
    if lot.status is LotStatus.CONSUMED:
        raise ConflictError(f"lot {lot.lot_number!r} is consumed and cannot be split")
    total = sum(quantities, Decimal("0"))
    if total != lot.quantity:
        raise ValidationError(
            f"split quantities sum to {total} but the lot has {lot.quantity}",
            details={"sum": str(total), "lot_quantity": str(lot.quantity)})
    if len(set(numbers)) != len(numbers):
        raise ValidationError("child lot numbers must be unique within the split")
    for n in numbers:
        if store.lot_key_exists(lot.item_id, lot.supplier_id, n):
            raise ValidationError(f"lot_number {n!r} already exists for this item and supplier")

    child_status = LotStatus.RELEASED if lot.status is LotStatus.RELEASED else LotStatus.AVAILABLE
    now = store.now()
    children: list[Lot] = []
    for qty, number in zip(quantities, numbers):
        child = Lot(store.new_id(), lot.item_id, number, qty, lot.unit, child_status,
                    lot.supplier_id, lot.supplier_lot_no, lot.received_at)
        store.add_lot(child)
        store.genealogy.append(GenealogyLink(
            link_id=store.new_id(), link_type=LinkType.SPLIT, qty=qty, created_at=now,
            parent_lot_id=lot.lot_id, child_lot_id=child.lot_id))
        children.append(child)
    lot.quantity = Decimal("0.000")
    mark_depleted_if_empty(lot)
    return children
