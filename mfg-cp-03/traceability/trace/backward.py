"""F-06 backward trace: serial or finished lot -> component lots and orders, up to raw material.

Levels: lots consumed directly by the producing order are level 1; every split/merge
ancestor step adds one. `depth` is the highest level reached.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional

from ..errors import NotFoundError, ValidationError
from ..genealogy import GenealogyIndex
from ._guard import Guard


@dataclass(frozen=True)
class BackwardTrace:
    lots: tuple[str, ...]
    production_orders: tuple[str, ...]
    depth: int
    untracked_production_orders: tuple[str, ...]   # orders with no recorded consumption

    def to_dict(self) -> dict:
        return {"lots": list(self.lots), "production_orders": list(self.production_orders),
                "depth": self.depth,
                "untracked_production_orders": list(self.untracked_production_orders)}


def backward_trace(index: GenealogyIndex, *, serial_no: Optional[str] = None,
                   lot_id: Optional[str] = None, max_depth: Optional[int] = None,
                   timeout_seconds: Optional[float] = None) -> BackwardTrace:
    """Pure breadth-first walk (TDD section 15). `index` is only read."""
    if (serial_no is None) == (lot_id is None):
        raise ValidationError("provide exactly one of serial or lot")
    guard = Guard(max_depth, timeout_seconds)

    lots: dict[str, int] = {}                      # lot_id -> level (insertion ordered)
    pos: dict[str, None] = {}
    untracked: dict[str, None] = {}
    queue: deque = deque()

    if serial_no is not None:
        for link in index.pack_by_serial.get(serial_no, ()):
            queue.append(("po", link.po_id, 0))
    else:
        queue.append(("lot", lot_id, 0))
    seen_lots = {lot_id} if lot_id is not None else set()
    seen_pos: set[str] = set()

    while queue:
        guard.tick()
        kind, node, level = queue.popleft()
        if kind == "po":
            if node in seen_pos:
                continue
            seen_pos.add(node)
            pos[node] = None
            consumed = index.consume_by_po.get(node, ())
            if not consumed:
                untracked[node] = None
            for link in consumed:
                _visit_lot(link.parent_lot_id, level + 1, lots, seen_lots, queue, guard)
        else:
            for link in index.parents_by_child.get(node, ()):           # split / merge
                _visit_lot(link.parent_lot_id, level + 1, lots, seen_lots, queue, guard)
            for link in index.pack_by_finished_lot.get(node, ()):       # finished lot -> order
                queue.append(("po", link.po_id, level))
    return BackwardTrace(tuple(lots), tuple(pos), max(lots.values(), default=0),
                         tuple(untracked))


def _visit_lot(lot_id, level, lots, seen_lots, queue, guard) -> None:
    if lot_id in seen_lots:
        return
    guard.check_depth(level)
    seen_lots.add(lot_id)
    lots[lot_id] = level
    queue.append(("lot", lot_id, level))


def trace_backward(store, *, serial: Optional[str] = None, lot: Optional[str] = None,
                   max_depth: Optional[int] = None,
                   timeout_seconds: Optional[float] = None) -> dict:
    """Store-facing wrapper: 404 for unknown subjects, enriches lot ids with details."""
    if serial is not None and lot is not None:
        raise ValidationError("provide exactly one of serial or lot")
    if serial is not None:
        store.get_serial(serial)
    elif lot is not None:
        store.get_lot(lot)
    else:
        raise ValidationError("provide exactly one of serial or lot")
    result = backward_trace(store.genealogy.index, serial_no=serial, lot_id=lot,
                            max_depth=max_depth, timeout_seconds=timeout_seconds)
    out = result.to_dict()
    out["query"] = {"serial": serial} if serial is not None else {"lot": lot}
    out["lot_details"] = [
        {"lot_id": i, "lot_number": store.lots[i].lot_number, "item_id": store.lots[i].item_id}
        for i in result.lots if i in store.lots]
    return out
