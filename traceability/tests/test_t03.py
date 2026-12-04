import pytest

from traceability.holds.hold import place_hold, release_lot
from traceability.lots.merge import merge_lots
from traceability.lots.split import split_lot
from traceability.production.consume import consume_lot
from traceability.shipments.ship import create_shipment


def test_t03_hold_and_release_flow(sample_raw_lot):
    place_hold(sample_raw_lot, "Surface scratch check")
    assert sample_raw_lot["status"] == "hold"

    release_lot(sample_raw_lot, "QA-PASS-2026")
    assert sample_raw_lot["status"] == "released"
    assert sample_raw_lot["qa_approval_ref"] == "QA-PASS-2026"


def test_t03_block_held_lot_across_operations(sample_raw_lot):
    place_hold(sample_raw_lot, "Dimension audit")
    peer_lot = {
        "lot_id": "LOT-002",
        "item_id": "STEEL-01",
        "supplier_id": "SUP-A",
        "qty": 50.0,
        "status": "available",
    }

    with pytest.raises(ValueError, match="409"):
        split_lot(sample_raw_lot, [60.0, 40.0])

    with pytest.raises(ValueError, match="409"):
        merge_lots([sample_raw_lot, peer_lot], "LOT-003")

    with pytest.raises(ValueError, match="409"):
        consume_lot({"LOT-001": sample_raw_lot}, "LOT-001", "FIN-501", 20.0, "PO-01")

    with pytest.raises(ValueError, match="409"):
        create_shipment({}, {"LOT-001": sample_raw_lot}, "SHIP-01", "CUST-ACME", "LOT-001", 10.0)