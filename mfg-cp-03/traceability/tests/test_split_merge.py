from decimal import Decimal

import pytest

from traceability.errors import ConflictError, ValidationError
from traceability.holds.hold import place_hold
from traceability.lots.merge import merge_lots
from traceability.lots.split import split_lot
from traceability.models import LinkType, LotStatus


def test_t01_split_sums_accepted(b, store):
    parent = b.lot("L100", qty=100)
    kids = split_lot(store, parent.lot_id, [{"quantity": 60}, {"quantity": 40}])
    assert [k.quantity for k in kids] == [Decimal("60"), Decimal("40")]
    assert sum(k.quantity for k in kids) == Decimal("100")
    assert parent.quantity == 0 and parent.status is LotStatus.CONSUMED


def test_t02_invalid_split_is_422_and_changes_nothing(b, store):
    parent = b.lot("L100", qty=100)
    with pytest.raises(ValidationError) as e:
        split_lot(store, parent.lot_id, [{"quantity": 60}, {"quantity": 50}])
    assert e.value.http_status == 422
    assert parent.quantity == 100 and parent.status is LotStatus.AVAILABLE
    assert len(store.genealogy) == 0 and len(store.lots) == 1


def test_split_creates_parent_child_links(b, store):
    parent = b.lot("L100")
    kids = split_lot(store, parent.lot_id, [{"quantity": 70}, {"quantity": 30}])
    links = list(store.genealogy)
    assert len(links) == 2 and all(l.link_type is LinkType.SPLIT for l in links)
    assert {l.parent_lot_id for l in links} == {parent.lot_id}
    assert {l.child_lot_id for l in links} == {k.lot_id for k in kids}
    assert {l.qty for l in links} == {Decimal("70"), Decimal("30")}


def test_children_inherit_item_unit_supplier_and_get_unique_numbers(b, store):
    parent = b.lot("L100")
    k1, k2 = split_lot(store, parent.lot_id, [{"quantity": 50}, {"quantity": 50, "lot_number": "CUSTOM"}])
    assert (k1.item_id, k1.unit, k1.supplier_id, k1.supplier_lot_no) == \
           (parent.item_id, parent.unit, parent.supplier_id, parent.supplier_lot_no)
    assert (k1.lot_number, k2.lot_number) == ("L100-1", "CUSTOM")
    assert k1.received_at == parent.received_at


@pytest.mark.parametrize("parts", [[], [{"quantity": 100}], "x", [{"quantity": 100}, 5],
                                   [{"quantity": 100}, {"quantity": 0}],
                                   [{"quantity": 150}, {"quantity": -50}],
                                   [{"quantity": 50}, {"quantity": 50, "lot_number": "L100-1"}]])
def test_bad_split_requests_are_422(b, store, parts):
    parent = b.lot("L100")
    with pytest.raises(ValidationError):
        split_lot(store, parent.lot_id, parts)


def test_split_of_held_lot_is_409(b, store):
    parent = b.lot("L100")
    place_hold(store, parent.lot_id, "suspect")
    with pytest.raises(ConflictError) as e:
        split_lot(store, parent.lot_id, [{"quantity": 60}, {"quantity": 40}])
    assert e.value.http_status == 409


def test_split_of_consumed_lot_is_409(b, store):
    parent = b.lot("L100")
    split_lot(store, parent.lot_id, [{"quantity": 60}, {"quantity": 40}])
    with pytest.raises(ConflictError):
        split_lot(store, parent.lot_id, [{"quantity": 0.5}, {"quantity": 0.5}])


def test_split_after_partial_consumption_uses_remaining_quantity(b, store):
    parent = b.lot("L100")
    b.po("PO1")
    b.consume("PO1", parent, 40)
    split_lot(store, parent.lot_id, [{"quantity": 35}, {"quantity": 25}])


def test_merge_same_item_and_supplier(b, store):
    a, c = b.lot("A", qty=30), b.lot("C", qty=20)
    m = merge_lots(store, [a.lot_id, c.lot_id])
    assert m.quantity == 50 and m.item_id == a.item_id and m.supplier_id == a.supplier_id
    assert a.status is c.status is LotStatus.CONSUMED
    links = list(store.genealogy)
    assert [l.link_type for l in links] == [LinkType.MERGE, LinkType.MERGE]
    assert {l.parent_lot_id for l in links} == {a.lot_id, c.lot_id}
    assert {l.child_lot_id for l in links} == {m.lot_id}


def test_merge_rejects_different_item_supplier_unit_or_duplicates(b, store):
    a = b.lot("A")
    for other in (b.lot("B", item="OTHER"), b.lot("C", supplier="SUP-2"), b.lot("D", unit="pcs")):
        with pytest.raises(ValidationError):
            merge_lots(store, [a.lot_id, other.lot_id])
    with pytest.raises(ValidationError):
        merge_lots(store, [a.lot_id, a.lot_id])
    with pytest.raises(ValidationError):
        merge_lots(store, [a.lot_id])


def test_merge_blocks_held_lot_and_custom_number_must_be_unique(b, store):
    a, c, d = b.lot("A"), b.lot("C"), b.lot("D")
    place_hold(store, c.lot_id)
    with pytest.raises(ConflictError):
        merge_lots(store, [a.lot_id, c.lot_id])
    with pytest.raises(ValidationError):
        merge_lots(store, [a.lot_id, d.lot_id], lot_number="A")
    assert merge_lots(store, [a.lot_id, d.lot_id], lot_number="MERGED").lot_number == "MERGED"
