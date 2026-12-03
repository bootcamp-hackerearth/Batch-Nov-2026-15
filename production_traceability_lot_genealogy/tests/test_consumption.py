
import pytest
from datetime import datetime

from traceability.production.consumption import Consumption


def test_valid_consumption_creation():
    consumption = Consumption(
        production_order=501,
        operation_seq=2,
        lot_id=101,
        qty_used=25,
        consumed_at=datetime(2026, 12, 3, 10, 30),
    )

    assert consumption.production_order == 501
    assert consumption.operation_seq == 2
    assert consumption.lot_id == 101
    assert consumption.qty_used == 25
    assert consumption.consumed_at == datetime(2026, 12, 3, 10, 30)


def test_consumption_rejects_invalid_quantity():
    with pytest.raises(ValueError):
        Consumption(
            production_order=501,
            operation_seq=2,
            lot_id=101,
            qty_used=0,
            consumed_at=datetime(2026, 12, 3, 10, 30),
        )


def test_consumption_rejects_invalid_lot_id():
    with pytest.raises(ValueError):
        Consumption(
            production_order=501,
            operation_seq=2,
            lot_id=0,
            qty_used=25,
            consumed_at=datetime(2026, 12, 3, 10, 30),
        )


def test_consumption_creates_genealogy_link():
    consumption = Consumption(
        production_order=501,
        operation_seq=2,
        lot_id=101,
        qty_used=25,
        consumed_at=datetime(2026, 12, 3, 10, 30),
    )

    link = consumption.to_genealogy_link(link_id=10)

    assert link.link_id == 10
    assert link.link_type == "CONSUMPTION"
    assert link.parent_lot_id == 101
    assert link.po_id == 501
    assert link.operation_seq == 2
    assert link.qty == 25
    assert link.created_at == consumption.consumed_at
