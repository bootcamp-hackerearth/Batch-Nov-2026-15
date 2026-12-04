"""F-06 forward trace: component lot -> orders, serials, shipments, customers (R-05: no pruning)."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional, Sequence

from ..errors import ValidationError
from ..genealogy import GenealogyIndex, ShipmentIndex
from ._guard import Guard


@dataclass(frozen=True)
class ForwardTrace:
    lots: tuple[str, ...]                 # start lots first, then descendants (BFS order)
    production_orders: tuple[str, ...]
    serials: tuple[str, ...]
    shipments: tuple[str, ...]
    customers: tuple[str, ...]
    depth: int

    def to_dict(self) -> dict:
        return {"lots": list(self.lots), "production_orders": list(self.production_orders),
                "serials": list(self.serials), "shipments": list(self.shipments),
                "customers": list(self.customers), "depth": self.depth}


def forward_trace(index: GenealogyIndex, shipment_index: ShipmentIndex,
                  start_lot_ids: Sequence[str], *, max_depth: Optional[int] = None,
                  timeout_seconds: Optional[float] = None) -> ForwardTrace:
    """Pure breadth-first walk (TDD section 15). Inputs are only read.

    Every serial of an order that consumed a reached lot is included: consumption is
    recorded per order, not per unit, so nothing can be safely pruned (R-05).
    """
    if not start_lot_ids:
        raise ValidationError("at least one start lot is required")
    guard = Guard(max_depth, timeout_seconds)
    lots: dict[str, int] = {}
    pos: dict[str, None] = {}
    serials: set[str] = set()
    queue: deque = deque()
    for lid in start_lot_ids:
        if lid not in lots:
            lots[lid] = 0
            queue.append((lid, 0))

    while queue:
        guard.tick()
        lot_id, level = queue.popleft()
        for link in index.children_by_parent.get(lot_id, ()):          # split / merge
            _add_lot(link.child_lot_id, level + 1, lots, queue, guard)
        for link in index.consume_by_lot.get(lot_id, ()):              # consumed by an order
            po = link.po_id
            if po in pos:
                continue
            pos[po] = None
            for out in index.pack_by_po.get(po, ()):
                if out.serial_no is not None:
                    serials.add(out.serial_no)
                if out.child_lot_id is not None:                        # finished-goods lot
                    _add_lot(out.child_lot_id, level + 1, lots, queue, guard)

    ship_ids: set[str] = set()
    for sn in serials:
        for line in shipment_index.lines_by_serial.get(sn, ()):
            ship_ids.add(line.ship_id)
    for lid in lots:
        for line in shipment_index.lines_by_lot.get(lid, ()):
            ship_ids.add(line.ship_id)
    customers = {shipment_index.shipments[s].customer_id for s in ship_ids}
    return ForwardTrace(tuple(lots), tuple(sorted(pos)), tuple(sorted(serials)),
                        tuple(sorted(ship_ids)), tuple(sorted(customers)),
                        max(lots.values(), default=0))


def _add_lot(lot_id, level, lots, queue, guard) -> None:
    if lot_id in lots:
        return
    guard.check_depth(level)
    lots[lot_id] = level
    queue.append((lot_id, level))


def trace_forward(store, lot: str, *, max_depth: Optional[int] = None,
                  timeout_seconds: Optional[float] = None) -> dict:
    store.get_lot(lot)                                                  # 404
    result = forward_trace(store.genealogy.index, store.shipment_index, [lot],
                           max_depth=max_depth, timeout_seconds=timeout_seconds)
    out = result.to_dict()
    out["query"] = {"lot": lot}
    return out
