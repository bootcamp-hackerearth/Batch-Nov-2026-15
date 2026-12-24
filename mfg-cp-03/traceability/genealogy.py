"""Append-only genealogy log (R-04) and the lookup indexes used by trace queries.

Storage decision: adjacency indexes over relational-style link rows. A graph database is
not needed - every trace is a breadth-first walk over these dictionaries, O(links reached).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from typing import Callable, Iterable, Iterator, Optional

from .errors import NotFoundError, ValidationError
from .models import GenealogyLink, LinkType, Shipment, ShipmentLine
from .validation import clean_text


class GenealogyIndex:
    """Read-optimised views of the link rows. Built incrementally or from a link list."""

    def __init__(self) -> None:
        self.consume_by_lot: dict[str, list[GenealogyLink]] = defaultdict(list)
        self.consume_by_po: dict[str, list[GenealogyLink]] = defaultdict(list)
        self.children_by_parent: dict[str, list[GenealogyLink]] = defaultdict(list)  # split/merge
        self.parents_by_child: dict[str, list[GenealogyLink]] = defaultdict(list)    # split/merge
        self.pack_by_po: dict[str, list[GenealogyLink]] = defaultdict(list)
        self.pack_by_serial: dict[str, list[GenealogyLink]] = defaultdict(list)
        self.pack_by_finished_lot: dict[str, list[GenealogyLink]] = defaultdict(list)

    def add(self, link: GenealogyLink) -> None:
        t = link.link_type
        if t is LinkType.CONSUME:
            self.consume_by_lot[link.parent_lot_id].append(link)
            self.consume_by_po[link.po_id].append(link)
        elif t in (LinkType.SPLIT, LinkType.MERGE):
            self.children_by_parent[link.parent_lot_id].append(link)
            self.parents_by_child[link.child_lot_id].append(link)
        elif t is LinkType.PACK:
            self.pack_by_po[link.po_id].append(link)
            if link.serial_no is not None:
                self.pack_by_serial[link.serial_no].append(link)
            if link.child_lot_id is not None:
                self.pack_by_finished_lot[link.child_lot_id].append(link)
        # SHIP links are audit rows; shipment lines are the query source (ShipmentIndex).

    @classmethod
    def from_links(cls, links: Iterable[GenealogyLink]) -> "GenealogyIndex":
        idx = cls()
        for link in links:
            idx.add(link)
        return idx


class ShipmentIndex:
    def __init__(self) -> None:
        self.shipments: dict[str, Shipment] = {}
        self.lines_by_serial: dict[str, list[ShipmentLine]] = defaultdict(list)
        self.lines_by_lot: dict[str, list[ShipmentLine]] = defaultdict(list)
        self.lines_by_ship: dict[str, list[ShipmentLine]] = defaultdict(list)

    def add(self, shipment: Shipment, lines: Iterable[ShipmentLine]) -> None:
        self.shipments[shipment.ship_id] = shipment
        for line in lines:
            self.lines_by_ship[shipment.ship_id].append(line)
            if line.serial_no is not None:
                self.lines_by_serial[line.serial_no].append(line)
            if line.lot_id is not None:
                self.lines_by_lot[line.lot_id].append(line)


class GenealogyLog:
    """Append-only: exposes append, get, iteration and length - no update or delete."""

    def __init__(self) -> None:
        self._links: list[GenealogyLink] = []
        self._by_id: dict[str, GenealogyLink] = {}
        self.index = GenealogyIndex()

    def append(self, link: GenealogyLink) -> GenealogyLink:
        if link.link_id in self._by_id:
            raise ValidationError(f"link_id {link.link_id} already exists")
        self._links.append(link)
        self._by_id[link.link_id] = link
        self.index.add(link)
        return link

    def get(self, link_id: str) -> GenealogyLink:
        try:
            return self._by_id[link_id]
        except KeyError:
            raise NotFoundError(f"genealogy link {link_id} not found") from None

    def __iter__(self) -> Iterator[GenealogyLink]:
        return iter(self._links)

    def __len__(self) -> int:
        return len(self._links)


def record_correction(store, link_id: str, reason: str, **overrides) -> GenealogyLink:
    """R-04: a correction is a NEW row carrying a reason; the original row is untouched.

    Traces then include both rows, which is conservative (over-inclusive) for recalls.
    """
    reason = clean_text(reason, "reason")
    original = store.genealogy.get(link_id)
    allowed = {"parent_lot_id", "child_lot_id", "po_id", "operation_seq", "serial_no", "qty"}
    bad = set(overrides) - allowed
    if bad:
        raise ValidationError(f"cannot override {sorted(bad)}")
    new = replace(original, link_id=store.new_id(), created_at=store.now(),
                  reason=reason, corrects_link_id=original.link_id, **overrides)
    return store.genealogy.append(new)
