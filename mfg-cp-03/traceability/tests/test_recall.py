from datetime import date
from decimal import Decimal

import pytest

from traceability.errors import NotFoundError
from traceability.lots.split import split_lot
from traceability.shipments.ship import create_shipment
from traceability.trace.recall import recall_scope


def build_t06(b, store):
    """PO1 used lots A and C -> S1,S2 shipped to C1,C2. PO2 used only C -> S9 (in stock), S10 -> C3."""
    a, c = b.lot("A", qty=100), b.lot("C", qty=100)
    b.po("PO1"); b.po("PO2")
    b.consume("PO1", a, 40); b.consume("PO1", c, 10); b.consume("PO2", c, 30)
    s1, s2, s9, s10 = (b.serial("PO1"), b.serial("PO1"), b.serial("PO2"), b.serial("PO2"))
    create_shipment(store, "SH1", "C1", [{"serial_no": s1}], date(2026, 3, 1))
    create_shipment(store, "SH2", "C2", [{"serial_no": s2}], date(2026, 3, 2))
    create_shipment(store, "SH3", "C3", [{"serial_no": s10}], date(2026, 3, 3))
    return a, c, (s1, s2, s9, s10)


def test_t06_recall_of_lot_a_excludes_s9_and_c3(b, store):
    a, c, (s1, s2, s9, s10) = build_t06(b, store)
    r = recall_scope(store, "A")
    assert set(r["serials"]) == {s1, s2}
    assert s9 not in r["serials"] and s10 not in r["serials"]
    assert set(r["customers"]) == {"C1", "C2"} and "C3" not in r["customers"]
    assert {s["ship_id"] for s in r["shipments"]} == {"SH1", "SH2"}
    assert r["in_stock_qty"] == Decimal("60")           # 100 received - 40 consumed
    assert r["production_orders"] == ["PO1"]


def test_recall_of_lot_c_includes_both_orders(b, store):
    a, c, (s1, s2, s9, s10) = build_t06(b, store)
    r = recall_scope(store, "C")
    assert set(r["serials"]) == {s1, s2, s9, s10} and set(r["customers"]) == {"C1", "C2", "C3"}
    assert r["serials_in_stock"] == [s9]
    assert r["in_stock_qty"] == Decimal("60")           # 100 - 10 - 30


def test_recall_shipment_detail_lists_only_affected_serials(b, store):
    a, c = b.lot("A"), b.lot("C")
    b.po("PO1"); b.po("PO2")
    b.consume("PO1", a, 10); b.consume("PO2", c, 10)
    affected, other = b.serial("PO1"), b.serial("PO2")
    create_shipment(store, "MIXED", "C1", [{"serial_no": affected}, {"serial_no": other}])
    r = recall_scope(store, "A")
    assert r["shipments"][0]["serials"] == [affected]    # R-06: other serial not listed


def test_in_stock_covers_split_children_and_shipped_lot_quantities(b, store):
    a = b.lot("A", qty=100)
    k1, k2 = split_lot(store, a.lot_id, [{"quantity": 60}, {"quantity": 40}])
    b.po("PO1")
    b.consume("PO1", k1, 25)
    create_shipment(store, "SH1", "C1", [{"lot_id": k2.lot_id, "qty": 15}])
    r = recall_scope(store, "A")
    assert r["in_stock_qty"] == Decimal("60")            # 35 + 25
    assert {l["lot_number"] for l in r["in_stock_lots"]} == {"A-1", "A-2"}
    assert r["shipments"][0]["lots"] == [{"lot_id": k2.lot_id, "qty": Decimal("15")}]
    assert r["customers"] == ["C1"]


def test_recall_by_number_matches_every_item_with_that_number(b, store):
    x = b.lot("DUP", item="I1")
    y = b.lot("DUP", item="I2")
    r = recall_scope(store, "DUP")
    assert set(r["matched_lots"]) == {x.lot_id, y.lot_id}
    assert set(r["in_stock_by_item"]) == {"I1", "I2"}


def test_unknown_lot_number_is_404(store):
    with pytest.raises(NotFoundError):
        recall_scope(store, "NOPE")
