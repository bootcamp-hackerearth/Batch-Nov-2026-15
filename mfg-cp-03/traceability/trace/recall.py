"""F-07 recall scope (R-06): only what the forward trace of the affected lot(s) reaches."""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Mapping, Optional, Sequence

from ..errors import NotFoundError
from ..genealogy import ShipmentIndex
from ..models import Lot, Serial, SerialStatus
from ..validation import clean_text
from .forward import ForwardTrace, forward_trace

ZERO = Decimal("0.000")


def build_recall_report(forward: ForwardTrace, matched: Sequence[Lot], lots: Mapping[str, Lot],
                        serials: Mapping[str, Serial], shipment_index: ShipmentIndex) -> dict:
    """Pure: turn a forward trace into the recall list.

    in_stock_qty = remaining quantity of reached lots of the recalled item(s), i.e. the
    affected lot and its split/merge descendants that are not yet consumed or shipped.
    Finished-goods stock is listed separately because it uses a different item/unit.
    """
    affected_serials = set(forward.serials)
    affected_lots = set(forward.lots)

    shipments = []
    for ship_id in forward.shipments:
        sh = shipment_index.shipments[ship_id]
        lines = shipment_index.lines_by_ship[ship_id]
        shipments.append({
            "ship_id": ship_id, "customer_id": sh.customer_id, "ship_date": sh.ship_date,
            "serials": sorted(l.serial_no for l in lines if l.serial_no in affected_serials),
            "lots": [{"lot_id": l.lot_id, "qty": l.qty} for l in lines
                     if l.lot_id is not None and l.lot_id in affected_lots],
        })

    recalled_items = {l.item_id for l in matched}
    in_stock_lots, by_item = [], {}
    for lid in forward.lots:
        lot = lots[lid]
        if lot.quantity <= 0:
            continue
        in_stock_lots.append({"lot_id": lid, "lot_number": lot.lot_number, "item_id": lot.item_id,
                              "unit": lot.unit, "quantity": lot.quantity,
                              "status": lot.status.value})
        if lot.item_id in recalled_items:
            entry = by_item.setdefault(lot.item_id, {"unit": lot.unit, "quantity": ZERO})
            entry["quantity"] += lot.quantity
    return {
        "matched_lots": [l.lot_id for l in matched],
        "affected_lots": list(forward.lots),
        "production_orders": list(forward.production_orders),
        "serials": list(forward.serials),
        "shipments": shipments,
        "customers": list(forward.customers),
        "in_stock_qty": sum((e["quantity"] for e in by_item.values()), ZERO),
        "in_stock_by_item": by_item,
        "in_stock_lots": in_stock_lots,
        "serials_in_stock": [s for s in forward.serials
                             if serials[s].status is SerialStatus.PRODUCED],
        "depth": forward.depth,
    }


def recall_scope(store, lot_number: str, *, max_depth: Optional[int] = None,
                 timeout_seconds: Optional[float] = None) -> dict:
    """Recall by lot number. A number may exist for several items/suppliers (R-03), so every
    matching lot is recalled. 404 if the number is unknown."""
    number = clean_text(lot_number, "lot_number")
    matched = store.lots_by_number(number)
    if not matched:
        raise NotFoundError(f"lot number {number!r} not found")
    fwd = forward_trace(store.genealogy.index, store.shipment_index,
                        [l.lot_id for l in matched], max_depth=max_depth,
                        timeout_seconds=timeout_seconds)
    report = build_recall_report(fwd, matched, store.lots, store.serials, store.shipment_index)
    report["lot_number"] = number
    return report
