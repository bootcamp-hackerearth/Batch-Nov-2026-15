"""F-03 Consumption (R-02). Every call appends one 'consume' genealogy row (BR-01)."""
from __future__ import annotations

from typing import Any

from ..errors import ValidationError
from ..holds.hold import ensure_not_on_hold
from ..lots.lot import mark_depleted_if_empty
from ..models import GenealogyLink, LinkType
from ..validation import to_operation_seq, to_quantity


def consume_lot(store, po_id: str, lot_id: str, operation_seq: Any, qty: Any) -> GenealogyLink:
    po = store.get_production_order(po_id)
    lot = store.get_lot(lot_id)
    seq = to_operation_seq(operation_seq)
    used = to_quantity(qty, "qty")
    ensure_not_on_hold(lot, "consumed")                       # 409
    if used > lot.quantity:                                   # quantity never below zero
        raise ValidationError(
            f"qty {used} is above the available {lot.quantity}",
            details={"available": str(lot.quantity)})
    lot.quantity -= used
    mark_depleted_if_empty(lot)
    return store.genealogy.append(GenealogyLink(
        link_id=store.new_id(), link_type=LinkType.CONSUME, qty=used, created_at=store.now(),
        parent_lot_id=lot.lot_id, po_id=po.po_id, operation_seq=seq))


def consumption_records(store, po_id: str) -> list[dict]:
    """The F-03 record shape: production_order, operation_seq, lot_id, qty_used, consumed_at."""
    store.get_production_order(po_id)
    return [{"production_order": l.po_id, "operation_seq": l.operation_seq,
             "lot_id": l.parent_lot_id, "qty_used": l.qty, "consumed_at": l.created_at}
            for l in store.genealogy.index.consume_by_po.get(po_id, [])]
