import pytest

from traceability.errors import ConflictError, ValidationError
from traceability.holds.hold import place_hold, release_hold
from traceability.models import LotStatus
from traceability.shipments.ship import create_shipment
from traceability.trace.forward import trace_forward


def test_ac02_held_lot_cannot_be_issued_until_released(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    place_hold(store, lot.lot_id, "out of spec")
    assert lot.status is LotStatus.HOLD
    with pytest.raises(ConflictError):
        b.consume("PO1", lot, 1)
    release_hold(store, lot.lot_id, "QA-2026-001")
    assert lot.status is LotStatus.RELEASED
    b.consume("PO1", lot, 1)                      # now allowed
    assert lot.quantity == 99


def test_release_requires_approval_reference(b, store):
    lot = b.lot("L1")
    place_hold(store, lot.lot_id)
    for ref in (None, "", "   "):
        with pytest.raises(ValidationError) as e:
            release_hold(store, lot.lot_id, ref)
        assert e.value.http_status == 422
    assert lot.status is LotStatus.HOLD


def test_cannot_hold_a_consumed_lot(b, store):
    lot = b.lot("L1", qty=5)
    b.po("PO1")
    b.consume("PO1", lot, 5)
    with pytest.raises(ConflictError):
        place_hold(store, lot.lot_id, "late")


def test_release_of_lot_not_on_hold_is_409(b, store):
    lot = b.lot("L1")
    with pytest.raises(ConflictError):
        release_hold(store, lot.lot_id, "QA-1")


def test_hold_is_idempotent_and_released_lot_can_be_held_again(b, store):
    lot = b.lot("L1")
    place_hold(store, lot.lot_id, "a")
    place_hold(store, lot.lot_id, "b")
    assert [e.action for e in store.hold_log] == ["hold"]
    release_hold(store, lot.lot_id, "QA-1")
    place_hold(store, lot.lot_id, "again")
    assert lot.status is LotStatus.HOLD
    assert [(e.action, e.note) for e in store.hold_log] == \
           [("hold", "a"), ("release", "QA-1"), ("hold", "again")]


def test_held_lot_cannot_be_shipped(b, store):
    lot = b.lot("L1")
    place_hold(store, lot.lot_id)
    with pytest.raises(ConflictError):
        create_shipment(store, "SH1", "C1", [{"lot_id": lot.lot_id, "qty": 1}])
    assert "SH1" not in store.shipments


def test_hold_and_release_leave_existing_traces_unchanged(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    b.consume("PO1", lot, 10)
    b.serial("PO1")
    before_links = len(store.genealogy)
    before = trace_forward(store, lot.lot_id)
    place_hold(store, lot.lot_id, "x")
    release_hold(store, lot.lot_id, "QA-1")
    assert len(store.genealogy) == before_links
    assert trace_forward(store, lot.lot_id) == before
