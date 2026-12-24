from decimal import Decimal

import pytest

from traceability.errors import ConflictError, NotFoundError, ValidationError
from traceability.holds.hold import place_hold
from traceability.models import LinkType, LotStatus
from traceability.production.consume import consume_lot, consumption_records


def test_consumption_is_recorded_and_reduces_quantity(b, store):
    lot = b.lot("L1", qty=100)
    b.po("PO1")
    link = b.consume("PO1", lot, 30, seq=20)
    assert lot.quantity == 70 and lot.status is LotStatus.AVAILABLE
    assert (link.link_type, link.po_id, link.parent_lot_id, link.operation_seq, link.qty) == \
           (LinkType.CONSUME, "PO1", lot.lot_id, 20, Decimal("30"))
    rec = consumption_records(store, "PO1")[0]
    assert rec["production_order"] == "PO1" and rec["lot_id"] == lot.lot_id
    assert rec["operation_seq"] == 20 and rec["qty_used"] == 30 and rec["consumed_at"]


def test_same_lot_at_several_operations_gives_several_rows(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    b.consume("PO1", lot, 10, seq=10)
    b.consume("PO1", lot, 15, seq=20)
    assert [r["operation_seq"] for r in consumption_records(store, "PO1")] == [10, 20]


def test_t03_consumption_on_hold_is_409(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    place_hold(store, lot.lot_id, "supplier alert")
    with pytest.raises(ConflictError) as e:
        b.consume("PO1", lot, 5)
    assert e.value.http_status == 409
    assert lot.quantity == 100 and len(store.genealogy) == 0


def test_qty_above_available_is_422_and_never_negative(b, store):
    lot = b.lot("L1", qty=10)
    b.po("PO1")
    with pytest.raises(ValidationError) as e:
        b.consume("PO1", lot, 10.001)
    assert e.value.http_status == 422 and lot.quantity == 10


def test_consuming_everything_marks_lot_consumed_then_further_use_is_422(b, store):
    lot = b.lot("L1", qty=10)
    b.po("PO1")
    b.consume("PO1", lot, 10)
    assert lot.quantity == 0 and lot.status is LotStatus.CONSUMED
    with pytest.raises(ValidationError):
        b.consume("PO1", lot, 1)


@pytest.mark.parametrize("qty,seq", [(0, 10), (-1, 10), ("x", 10), (5, 0), (5, "a")])
def test_invalid_inputs_are_422(b, store, qty, seq):
    lot = b.lot("L1")
    b.po("PO1")
    with pytest.raises(ValidationError):
        consume_lot(store, "PO1", lot.lot_id, seq, qty)


def test_unknown_order_or_lot_is_404(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    with pytest.raises(NotFoundError):
        consume_lot(store, "NOPE", lot.lot_id, 10, 1)
    with pytest.raises(NotFoundError):
        consume_lot(store, "PO1", "nope", 10, 1)
