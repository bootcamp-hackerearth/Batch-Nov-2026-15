from datetime import datetime
import pytest

from traceability.production.consumption import Consumption


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def test_valid_consumption_creation():
    lot_101 = _lot_uuid(101)
    consumption = Consumption(
        production_order="PO-501",
        operation_seq=2,
        lot_id=lot_101,
        qty_used=25,
        consumed_at=datetime(2026, 12, 3, 10, 30),
    )

    assert consumption.production_order == "PO-501"
    assert consumption.operation_seq == 2
    assert consumption.lot_id == lot_101
    assert consumption.qty_used == 25
    assert consumption.consumed_at == datetime(2026, 12, 3, 10, 30)


def test_consumption_rejects_invalid_quantity():
    with pytest.raises(ValueError):
        Consumption(
            production_order="PO-501",
            operation_seq=2,
            lot_id=_lot_uuid(101),
            qty_used=0,
            consumed_at=datetime(2026, 12, 3, 10, 30),
        )


def test_consumption_rejects_invalid_lot_id():
    with pytest.raises(ValueError, match="Invalid UUID"):
        Consumption(
            production_order="PO-501",
            operation_seq=2,
            lot_id="not-a-uuid",
            qty_used=25,
            consumed_at=datetime(2026, 12, 3, 10, 30),
        )


def test_consumption_creates_genealogy_link():
    lot_101 = _lot_uuid(101)
    link_10 = _link_uuid(10)
    consumption = Consumption(
        production_order="PO-501",
        operation_seq=2,
        lot_id=lot_101,
        qty_used=25,
        consumed_at=datetime(2026, 12, 3, 10, 30),
    )

    link = consumption.to_genealogy_link(link_id=link_10)

    assert link.link_id == link_10
    assert link.link_type == "CONSUMPTION"
    assert link.parent_lot_id == lot_101
    assert link.po_id == "PO-501"
    assert link.operation_seq == 2
    assert link.qty == 25
    assert link.created_at == consumption.consumed_at