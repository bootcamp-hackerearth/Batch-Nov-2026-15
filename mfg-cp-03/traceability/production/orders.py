"""Production orders and finished-goods lots (dependencies of F-03 / F-05 / F-06)."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from ..errors import ValidationError
from ..lots.lot import create_lot
from ..models import GenealogyLink, LinkType, Lot, ProductionOrder
from ..validation import clean_text, to_quantity


def create_production_order(store, *, po_id, item_id, qty_planned, qty_good=0,
                            started_at: Optional[datetime] = None,
                            finished_at: Optional[datetime] = None) -> ProductionOrder:
    if started_at and finished_at and finished_at < started_at:
        raise ValidationError("finished_at cannot be earlier than started_at")
    po = ProductionOrder(
        po_id=clean_text(po_id, "po_id"), item_id=clean_text(item_id, "item_id"),
        qty_planned=to_quantity(qty_planned, "qty_planned"),
        qty_good=to_quantity(qty_good, "qty_good", allow_zero=True),
        started_at=started_at, finished_at=finished_at)
    return store.add_production_order(po)


def get_production_order(store, po_id: str) -> ProductionOrder:
    return store.get_production_order(po_id)


def register_finished_lot(store, po_id: str, *, lot_number, quantity, unit,
                          item_id: Optional[str] = None) -> Lot:
    """Create a finished-goods lot and link it to its order with a 'pack' row (BR-02)."""
    po = store.get_production_order(po_id)
    lot = create_lot(store, item_id=item_id or po.item_id, lot_number=lot_number,
                     quantity=quantity, unit=unit)
    store.genealogy.append(GenealogyLink(
        link_id=store.new_id(), link_type=LinkType.PACK, qty=lot.quantity,
        created_at=store.now(), child_lot_id=lot.lot_id, po_id=po.po_id))
    return lot
