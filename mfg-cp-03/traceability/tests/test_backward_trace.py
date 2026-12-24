import pytest

from traceability.errors import NotFoundError, TraceLimitError, TraceTimeoutError, ValidationError
from traceability.lots.merge import merge_lots
from traceability.lots.split import split_lot
from traceability.production.orders import register_finished_lot
from traceability.trace.backward import backward_trace, trace_backward


def test_t04_serial_made_from_lots_a_and_b(b, store):
    a, c = b.lot("A"), b.lot("B")
    b.po("PO1")
    b.consume("PO1", a, 10, seq=10)
    b.consume("PO1", c, 5, seq=20)
    s1 = b.serial("PO1")
    r = trace_backward(store, serial=s1)
    assert set(r["lots"]) == {a.lot_id, c.lot_id}
    assert r["production_orders"] == ["PO1"] and r["depth"] == 1
    assert {d["lot_number"] for d in r["lot_details"]} == {"A", "B"}
    assert r["untracked_production_orders"] == []


def test_trace_goes_up_through_split_to_raw_material(b, store):
    raw = b.lot("RAW", qty=100)
    k1, k2 = split_lot(store, raw.lot_id, [{"quantity": 60}, {"quantity": 40}])
    b.po("PO1")
    b.consume("PO1", k1, 10)
    sn = b.serial("PO1")
    r = trace_backward(store, serial=sn)
    assert set(r["lots"]) == {k1.lot_id, raw.lot_id}      # sibling k2 is NOT included
    assert r["depth"] == 2


def test_trace_goes_up_through_merge_to_all_sources(b, store):
    x, y = b.lot("X", qty=30), b.lot("Y", qty=20)
    m = merge_lots(store, [x.lot_id, y.lot_id])
    b.po("PO1")
    b.consume("PO1", m, 10)
    r = trace_backward(store, serial=b.serial("PO1"))
    assert set(r["lots"]) == {m.lot_id, x.lot_id, y.lot_id}


def test_backward_from_finished_lot_and_multi_level_orders(b, store):
    comp = b.lot("COMP")
    b.po("PO-SUB", item="SUB")
    b.consume("PO-SUB", comp, 10)
    sub = register_finished_lot(store, "PO-SUB", lot_number="SUB-1", quantity=5, unit="pcs")
    b.po("PO-FG")
    b.consume("PO-FG", sub, 5)
    fg = register_finished_lot(store, "PO-FG", lot_number="FG-1", quantity=5, unit="pcs")
    r = trace_backward(store, lot=fg.lot_id)
    assert set(r["lots"]) == {sub.lot_id, comp.lot_id}
    assert set(r["production_orders"]) == {"PO-FG", "PO-SUB"}
    assert r["depth"] == 2


def test_order_without_consumption_is_flagged_not_hidden(b, store):
    b.po("PO-LEGACY")
    sn = b.serial("PO-LEGACY")
    r = trace_backward(store, serial=sn)
    assert r["lots"] == [] and r["untracked_production_orders"] == ["PO-LEGACY"]


def test_unknown_subject_is_404_and_bad_query_is_422(b, store):
    with pytest.raises(NotFoundError):
        trace_backward(store, serial="nope")
    with pytest.raises(NotFoundError):
        trace_backward(store, lot="nope")
    with pytest.raises(ValidationError):
        trace_backward(store)
    with pytest.raises(ValidationError):
        trace_backward(store, serial="a", lot="b")


def test_depth_limit_raises_instead_of_returning_pruned_result(b, store):
    lot = b.lot("L0", qty=64)
    for i in range(4):
        lot = split_lot(store, lot.lot_id, [{"quantity": lot.quantity / 2}, {"quantity": lot.quantity / 2}])[0]
    b.po("PO1")
    b.consume("PO1", lot, 1)
    sn = b.serial("PO1")
    assert trace_backward(store, serial=sn)["depth"] == 5
    with pytest.raises(TraceLimitError):
        trace_backward(store, serial=sn, max_depth=3)


def test_timeout_guard(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    b.consume("PO1", lot, 1)
    sn = b.serial("PO1")
    with pytest.raises(TraceTimeoutError) as e:
        backward_trace(store.genealogy.index, serial_no=sn, timeout_seconds=0)
    assert e.value.http_status == 504


def test_pure_function_does_not_modify_index(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    b.consume("PO1", lot, 1)
    sn = b.serial("PO1")
    n = len(store.genealogy)
    r1 = backward_trace(store.genealogy.index, serial_no=sn)
    assert r1 == backward_trace(store.genealogy.index, serial_no=sn) and len(store.genealogy) == n
