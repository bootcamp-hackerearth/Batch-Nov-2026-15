"""F-04 merge: same item and supplier -> one new lot; sources are fully absorbed."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional, Sequence

from ..errors import ConflictError, ValidationError
from ..holds.hold import ensure_not_on_hold
from ..models import GenealogyLink, Lot, LotStatus, LinkType
from ..validation import clean_text
from .lot import mark_depleted_if_empty


def merge_lots(store, lot_ids: Sequence[str], lot_number: Optional[str] = None) -> Lot:
    if not isinstance(lot_ids, (list, tuple)) or len(lot_ids) < 2:
        raise ValidationError("a merge needs at least two lots")
    if len(set(lot_ids)) != len(lot_ids):
        raise ValidationError("a lot cannot be merged with itself")
    sources = [store.get_lot(i) for i in lot_ids]
    for s in sources:
        ensure_not_on_hold(s, "merged")
        if s.status is LotStatus.CONSUMED:
            raise ConflictError(f"lot {s.lot_number!r} is consumed and cannot be merged")
    first = sources[0]
    if any(s.item_id != first.item_id or s.supplier_id != first.supplier_id for s in sources):
        raise ValidationError("only lots of the same item and supplier can be merged")
    if any(s.unit != first.unit for s in sources):
        raise ValidationError("lots must share the same unit to be merged")

    new_id = store.new_id()
    number = clean_text(lot_number, "lot_number", required=False) or f"MRG-{new_id[:8]}"
    if store.lot_key_exists(first.item_id, first.supplier_id, number):
        raise ValidationError(f"lot_number {number!r} already exists for this item and supplier")

    total = sum((s.quantity for s in sources), Decimal("0"))
    supplier_lots = {s.supplier_lot_no for s in sources}
    status = LotStatus.RELEASED if all(s.status is LotStatus.RELEASED for s in sources) \
        else LotStatus.AVAILABLE
    merged = Lot(new_id, first.item_id, number, total, first.unit, status, first.supplier_id,
                 supplier_lots.pop() if len(supplier_lots) == 1 else None,
                 min(s.received_at for s in sources))
    store.add_lot(merged)
    now = store.now()
    for s in sources:
        store.genealogy.append(GenealogyLink(
            link_id=store.new_id(), link_type=LinkType.MERGE, qty=s.quantity, created_at=now,
            parent_lot_id=s.lot_id, child_lot_id=merged.lot_id))
        s.quantity = Decimal("0.000")
        mark_depleted_if_empty(s)
    return merged
