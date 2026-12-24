"""Tests for F-08 (Hold/Release) and Business Rules R-01, R-02, R-03 (including T-03)."""

from datetime import datetime
import pytest

from traceability.holds.hold import place_lot_on_hold, release_lot_from_hold
from traceability.ids import is_valid_uuid
from traceability.lots.lot import Lot, validate_unique_lot_number
from traceability.lots.lot_operations import split_lot
from traceability.production.consumption import consume_lot
from traceability.trace.backward import backward_trace
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def _make_lot(
    num: int = 1,
    lot_number: str = "LOT-001",
    qty: float = 100.0,
    status: str = "available",
) -> Lot:
    return Lot(
        lot_id=_lot_uuid(num),
        item_id="ITEM-10",
        lot_number=lot_number,
        quantity=qty,
        unit="kg",
        status=status,
        supplier_id="SUP-5",
        supplier_lot_no=f"SUP-{lot_number}",
        received_at=datetime(2026, 12, 1, 9, 0),
    )


def test_f08_hold_and_release_workflow():
    """Verify F-08: hold blocks consumption, release requires approval ref, traces unchanged."""
    now = datetime(2026, 12, 3, 10, 0)
    lot = _make_lot(num=1, qty=100.0)
    links = [GenealogyLink(_link_uuid(1), "CONSUMPTION", lot.lot_id, None, "PO-50", 10, None, 20.0, now)]

    hold_rec = place_lot_on_hold(lot, reason="Quality inspection", recorded_at=now)
    assert is_valid_uuid(hold_rec.hold_id)
    assert lot.status == "hold"
    assert hold_rec.action == "HOLD"

    with pytest.raises(ValueError, match="Quality approval reference"):
        release_lot_from_hold(lot, quality_approval_ref="   ")

    rel_rec = release_lot_from_hold(lot, quality_approval_ref="QA-2026-088", recorded_at=now)
    assert is_valid_uuid(rel_rec.hold_id)
    assert lot.status == "released"
    assert rel_rec.action == "RELEASE"

    assert backward_trace(_lot_uuid(50), links)["production_orders"] == []
    assert len(links) == 1


def test_t03_and_r02_consumption_and_split_blocked_on_hold():
    """Verify T-03 & R-02: held lots cannot be consumed or split."""
    now = datetime(2026, 12, 3, 11, 0)
    lot = _make_lot(num=2, qty=100.0, status="hold")

    with pytest.raises(ValueError, match="on hold"):
        consume_lot(
            lot,
            production_order="PO-101",
            operation_seq=1,
            qty_used=25.0,
            consumed_at=now,
        )

    c1 = _make_lot(num=3, lot_number="LOT-002-A", qty=60.0)
    c2 = _make_lot(num=4, lot_number="LOT-002-B", qty=40.0)
    with pytest.raises(ValueError, match="on hold"):
        split_lot(lot, [c1, c2])


def test_r01_split_quantities_and_r03_unique_lot_number():
    """Verify R-01 (exact split sum) and R-03 (unique lot_number per item & supplier)."""
    parent = _make_lot(num=10, lot_number="LOT-PARENT", qty=100.0)
    c1 = _make_lot(num=11, lot_number="LOT-C1", qty=60.0)
    c2 = _make_lot(num=12, lot_number="LOT-C2", qty=50.0)

    with pytest.raises(ValueError, match="Child quantities must equal parent quantity"):
        split_lot(parent, [c1, c2])

    dup = _make_lot(num=99, lot_number="LOT-PARENT", qty=50.0)
    with pytest.raises(ValueError, match="Duplicate lot_number"):
        validate_unique_lot_number(dup, [parent])

    diff_supplier = Lot(
        _lot_uuid(98),
        "ITEM-10",
        "LOT-PARENT",
        50.0,
        "kg",
        "available",
        "SUP-99",
        "SUP-99",
        datetime(2026, 12, 1),
    )
    validate_unique_lot_number(diff_supplier, [parent])