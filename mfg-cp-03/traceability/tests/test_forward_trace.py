from datetime import date

import pytest

from traceability.errors import NotFoundError, TraceLimitError
from traceability.lots.split import split_lot
from traceability.production.orders import register_finished_lot
from traceability.shipments.ship import create_shipment
from traceability.trace.forward import forward_trace, trace_forward


def test_t05_forward_trace_lot_a(b, store):
    a = b.lot("A")
    b.po("PO1")
    b.consume("PO1", a, 20)
    s1, s2 = b.serial("PO1"), b.serial("PO1")
    create_shipment(store, "SH1", "C1", [{"serial_no": s1}])
    create_shipment(store, "SH2", "C2", [{"serial_no": s2}])
    r = trace_forward(store, a.lot_id)
    assert r["production_orders"] == ["PO1"]
    assert set(r["serials"]) == {s1, s2}
    assert set(r["customers"]) == {"C1", "C2"}
    assert set(r["shipments"]) == {"SH1", "SH2"}


def test_r05_no_pruning_unshipped_and_shipped_serials_are_all_reached(b, store):
    a = b.lot("A")
    b.po("PO1")
    b.consume("PO1", a, 20)
    serials = [b.serial("PO1") for _ in range(5)]
    create_shipment(store, "SH1", "C1", [{"serial_no": serials[0]}])
    assert set(trace_forward(store, a.lot_id)["serials"]) == set(serials)


def test_forward_follows_split_children(b, store):
    a = b.lot("A")
    k1, k2 = split_lot(store, a.lot_id, [{"quantity": 60}, {"quantity": 40}])
    b.po("PO1"); b.po("PO2")
    b.consume("PO1", k1, 10); b.consume("PO2", k2, 10)
    s1, s2 = b.serial("PO1"), b.serial("PO2")
    create_shipment(store, "SH1", "C1", [{"serial_no": s1}])
    create_shipment(store, "SH2", "C2", [{"serial_no": s2}])
    r = trace_forward(store, a.lot_id)
    assert set(r["production_orders"]) == {"PO1", "PO2"} and set(r["customers"]) == {"C1", "C2"}
    assert set(r["lots"]) == {a.lot_id, k1.lot_id, k2.lot_id} and r["depth"] == 1
    # tracing from one child reaches only that child's branch
    assert trace_forward(store, k1.lot_id)["production_orders"] == ["PO1"]


def test_forward_reaches_finished_lots_and_their_shipments(b, store):
    comp = b.lot("COMP")
    b.po("PO-SUB")
    b.consume("PO-SUB", comp, 10)
    sub = register_finished_lot(store, "PO-SUB", lot_number="SUB-1", quantity=5, unit="pcs")
    b.po("PO-FG")
    b.consume("PO-FG", sub, 5)
    sn = b.serial("PO-FG")
    create_shipment(store, "SH1", "C1", [{"serial_no": sn}])
    r = trace_forward(store, comp.lot_id)
    assert set(r["production_orders"]) == {"PO-SUB", "PO-FG"} and sn in r["serials"]
    assert r["customers"] == ["C1"] and sub.lot_id in r["lots"]


def test_forward_includes_direct_lot_shipments(b, store):
    a = b.lot("A", qty=50)
    create_shipment(store, "SH1", "C9", [{"lot_id": a.lot_id, "qty": 10}], date(2026, 1, 1))
    r = trace_forward(store, a.lot_id)
    assert r["shipments"] == ["SH1"] and r["customers"] == ["C9"]


def test_lot_with_no_usage_returns_empty_sets(b, store):
    r = trace_forward(store, b.lot("A").lot_id)
    assert r["production_orders"] == r["serials"] == r["shipments"] == r["customers"] == []


def test_unknown_lot_is_404(store):
    with pytest.raises(NotFoundError):
        trace_forward(store, "nope")


def test_depth_limit(b, store):
    lot = b.lot("L0", qty=64)
    for _ in range(4):
        lot = split_lot(store, lot.lot_id, [{"quantity": lot.quantity / 2}, {"quantity": lot.quantity / 2}])[0]
    root = next(l for l in store.lots.values() if l.lot_number == "L0")
    assert trace_forward(store, root.lot_id)["depth"] == 4
    with pytest.raises(TraceLimitError):
        forward_trace(store.genealogy.index, store.shipment_index, [root.lot_id], max_depth=2)
