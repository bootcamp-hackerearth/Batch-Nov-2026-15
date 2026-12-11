import pytest

from traceability.lots.lot import create_lot, get_available_lots
from traceability.lots.split import split_lot


def test_t01_create_lot_and_enforce_uniqueness():
    lots = []
    created = create_lot(lots, "STEEL-01", "SUP-A", "BATCH-101", 100.0)
    assert created["lot_id"] == "LOT-001"
    assert len(get_available_lots(lots)) == 1

    with pytest.raises(ValueError, match="Duplicate lot"):
        create_lot(lots, "STEEL-01", "SUP-A", "BATCH-101", 50.0)


def test_t01_valid_60_40_split(sample_raw_lot):
    children, links = split_lot(sample_raw_lot, [60.0, 40.0])

    assert len(children) == 2
    assert [c["qty"] for c in children] == [60.0, 40.0]
    assert sample_raw_lot["qty"] == 0.0
    assert sample_raw_lot["status"] == "consumed"
    assert len(links) == 2
    assert all(link["type"] == "split" for link in links)