"""Deterministic synthetic dataset (TDD build step 1): 10 components, 3 products, 12 months,
~1M genealogy links (seed 42) plus 5 scripted scenarios with known trace answers.

Bulk rows are written straight to the store (bypassing per-call validation) for speed; they
are consistent by construction. Scripted scenarios use the real service functions.
"""
from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Optional

from ...holds.hold import place_hold
from ...lots.lot import create_lot
from ...lots.merge import merge_lots
from ...lots.split import split_lot
from ...models import (GenealogyLink, LinkType, Lot, ProductionOrder, Serial, SerialStatus,
                       Shipment, ShipmentLine)
from ...production.consume import consume_lot
from ...production.orders import create_production_order
from ...serials.serial import build_serial, register_serial
from ...shipments.ship import create_shipment
from ...store import TraceabilityStore

COMPONENTS = [f"COMP-{i:02d}" for i in range(1, 11)]
PRODUCTS = ["FG01", "FG02", "FG03"]
BOM = {"FG01": COMPONENTS[0:4], "FG02": COMPONENTS[3:7], "FG03": COMPONENTS[6:10]}
START = date(2025, 12, 1)
SERIALS_PER_PO = 500
SHIPPED_FRACTION = 0.9
SHIPMENT_SIZE = 50
ONE = Decimal("1.000")


@dataclass
class Dataset:
    store: TraceabilityStore
    scenarios: dict = field(default_factory=dict)
    bulk_sample: dict = field(default_factory=dict)


def generate_dataset(seed: int = 42, target_links: int = 1_000_000,
                     store: Optional[TraceabilityStore] = None) -> Dataset:
    rng = random.Random(seed)
    store = store or TraceabilityStore(clock=lambda: datetime(2026, 12, 1, tzinfo=timezone.utc))
    ds = Dataset(store)
    ds.scenarios = _scripted_scenarios(store)
    if target_links > len(store.genealogy):
        ds.bulk_sample = _bulk(store, rng, target_links)
    return ds


def _uid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def _bulk(store: TraceabilityStore, rng: random.Random, target: int) -> dict:
    links_per_po = SERIALS_PER_PO * (1 + SHIPPED_FRACTION) + 4
    n_pos = max(1, int((target - len(store.genealogy)) / links_per_po) + 1)
    lot_size = Decimal(SERIALS_PER_PO * 100)
    current: dict[str, Optional[Lot]] = {c: None for c in COMPONENTS}
    seq: dict[tuple, int] = {}
    ship_n, customer_n = 0, 50
    pending: list[str] = []
    sample = {}
    log = store.genealogy

    def flush(day: date, when: datetime, force=False):
        nonlocal ship_n
        while len(pending) >= SHIPMENT_SIZE or (force and pending):
            batch, pending[:] = pending[:SHIPMENT_SIZE], pending[SHIPMENT_SIZE:]
            ship_n += 1
            sh = Shipment(f"BULK-SH-{ship_n:06d}", f"CUST-{ship_n % customer_n:03d}", day)
            lines = [ShipmentLine(sh.ship_id, ONE, serial_no=s) for s in batch]
            store.add_shipment(sh, lines)
            for s in batch:
                store.serials[s].status = SerialStatus.SHIPPED
                log.append(GenealogyLink(_uid(rng), LinkType.SHIP, ONE, when,
                                         po_id=store.serials[s].po_id, serial_no=s))

    for i in range(n_pos):
        product = PRODUCTS[i % 3]
        day = START + timedelta(days=int(i * 365 / n_pos))
        when = datetime.combine(day, time(8, 0), tzinfo=timezone.utc)
        po_id = f"BULK-PO-{i + 1:06d}"
        store.add_production_order(ProductionOrder(po_id, product, Decimal(SERIALS_PER_PO),
                                                   Decimal(SERIALS_PER_PO), when, when))
        for op, comp in enumerate(BOM[product], start=10):
            lot = current[comp]
            if lot is None or lot.quantity < SERIALS_PER_PO:
                lot = Lot(_uid(rng), comp, f"{comp}-{day:%y%m%d}-{i}", lot_size, "pcs",
                          supplier_id=f"SUP-{rng.randint(1, 5)}", received_at=when)
                store.add_lot(lot)
                current[comp] = lot
            lot.quantity -= SERIALS_PER_PO
            log.append(GenealogyLink(_uid(rng), LinkType.CONSUME, Decimal(SERIALS_PER_PO), when,
                                     parent_lot_id=lot.lot_id, po_id=po_id, operation_seq=op))
        for _ in range(SERIALS_PER_PO):
            n = seq[(product, day)] = seq.get((product, day), 0) + 1
            sn = build_serial(product, day, n)
            store.serials[sn] = Serial(sn, product, po_id, when)
            log.append(GenealogyLink(_uid(rng), LinkType.PACK, ONE, when, po_id=po_id,
                                     serial_no=sn))
            if rng.random() < SHIPPED_FRACTION:
                pending.append(sn)
        flush(day, when)
        if i == n_pos // 2:
            first = log.index.consume_by_po[po_id][0]
            sample = {"po_id": po_id, "lot_id": first.parent_lot_id,
                      "serial_no": next(iter(log.index.pack_by_po[po_id])).serial_no}
    flush(day, when, force=True)
    return sample


def _scripted_scenarios(store: TraceabilityStore) -> dict:
    """Five scenarios with hand-checkable answers (used by T-04 .. T-06 and the demo)."""
    s = store
    sc: dict = {}

    def lot(num, item="SCN-COMP", qty=100):
        return create_lot(s, item_id=item, lot_number=num, quantity=qty, unit="kg",
                          supplier_id="SUP-X", supplier_lot_no=f"SL-{num}")

    def po(pid):
        return create_production_order(s, po_id=pid, item_id="SCN1", qty_planned=10)

    def serial(n, pid, d=date(2026, 3, 1)):
        return register_serial(s, build_serial("SCN1", d, n), "SCN1", pid).serial_no

    # 1 (T-04) serial S1 made from lots A and B in PO1
    a, b = lot("SC1-A"), lot("SC1-B")
    po("SC1-PO1")
    consume_lot(s, "SC1-PO1", a.lot_id, 10, 20)
    consume_lot(s, "SC1-PO1", b.lot_id, 20, 5)
    s1 = serial(1, "SC1-PO1")
    sc["T04"] = {"serial": s1, "lots": {a.lot_id, b.lot_id}, "pos": {"SC1-PO1"}}

    # 2 (T-05) lot A2 -> PO2 (S2a, S2b) -> shipped to C1, C2
    a2 = lot("SC2-A")
    po("SC2-PO")
    consume_lot(s, "SC2-PO", a2.lot_id, 10, 40)
    x, y = serial(2, "SC2-PO"), serial(3, "SC2-PO")
    create_shipment(s, "SC2-SH1", "C1", [{"serial_no": x}], date(2026, 3, 5))
    create_shipment(s, "SC2-SH2", "C2", [{"serial_no": y}], date(2026, 3, 6))
    sc["T05"] = {"lot": a2.lot_id, "pos": {"SC2-PO"}, "serials": {x, y},
                 "customers": {"C1", "C2"}, "shipments": {"SC2-SH1", "SC2-SH2"}}

    # 3 (T-06) recall of A3 excludes PO of lot C3 only (serial S9 unshipped, customer C3)
    a3, c3 = lot("SC3-A"), lot("SC3-C")
    po("SC3-PO1"); po("SC3-PO2")
    consume_lot(s, "SC3-PO1", a3.lot_id, 10, 40)
    consume_lot(s, "SC3-PO1", c3.lot_id, 20, 10)
    consume_lot(s, "SC3-PO2", c3.lot_id, 10, 30)
    p1, p2 = serial(4, "SC3-PO1"), serial(5, "SC3-PO1")
    s9, s10 = serial(9, "SC3-PO2"), serial(10, "SC3-PO2")
    create_shipment(s, "SC3-SH1", "C1", [{"serial_no": p1}], date(2026, 3, 7))
    create_shipment(s, "SC3-SH2", "C2", [{"serial_no": p2}], date(2026, 3, 7))
    create_shipment(s, "SC3-SH3", "C3", [{"serial_no": s10}], date(2026, 3, 8))
    sc["T06"] = {"lot_number": "SC3-A", "serials": {p1, p2}, "customers": {"C1", "C2"},
                 "excluded_serials": {s9, s10}, "excluded_customers": {"C3"},
                 "in_stock_qty": Decimal("60.000")}

    # 4 split chain: A4 (100) split 60/40, children consumed by different orders
    a4 = lot("SC4-A")
    c1, c2 = split_lot(s, a4.lot_id, [{"quantity": 60}, {"quantity": 40}])
    po("SC4-PO1"); po("SC4-PO2")
    consume_lot(s, "SC4-PO1", c1.lot_id, 10, 60)
    consume_lot(s, "SC4-PO2", c2.lot_id, 10, 10)
    q1, q2 = serial(6, "SC4-PO1"), serial(7, "SC4-PO2")
    create_shipment(s, "SC4-SH1", "C4", [{"serial_no": q1}, {"serial_no": q2}], date(2026, 3, 9))
    sc["SPLIT"] = {"lot": a4.lot_id, "pos": {"SC4-PO1", "SC4-PO2"}, "serials": {q1, q2},
                   "customers": {"C4"}, "lots": {a4.lot_id, c1.lot_id, c2.lot_id},
                   "in_stock_qty": Decimal("30.000")}

    # 5 merge: M1 + M2 merged, serial built from merged lot; backward reaches both sources
    m1, m2 = lot("SC5-M1", qty=30), lot("SC5-M2", qty=20)
    merged = merge_lots(s, [m1.lot_id, m2.lot_id])
    po("SC5-PO")
    consume_lot(s, "SC5-PO", merged.lot_id, 10, 25)
    m_serial = serial(8, "SC5-PO")
    sc["MERGE"] = {"serial": m_serial, "lots": {merged.lot_id, m1.lot_id, m2.lot_id},
                   "pos": {"SC5-PO"}}
    return sc
