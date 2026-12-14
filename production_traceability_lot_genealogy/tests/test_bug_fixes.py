"""Regression tests verifying Sprint 1 peer-review bug fixes (BUG-001, BUG-002, BUG-003)."""

from dataclasses import FrozenInstanceError
from datetime import datetime
import pytest

from traceability.lots.lot import Lot
from traceability.lots.lot_operations import (
    create_merge_genealogy_links,
    merge_lots,
    split_lot,
)
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import LotShipmentLine
from traceability.trace.genealogy_link import GenealogyLedger, GenealogyLink


def _make_lot(lot_id: int, qty: float, status: str = "available") -> Lot:
    return Lot(
        lot_id=lot_id,
        item_id=1,
        lot_number=f"LOT-{lot_id}",
        quantity=qty,
        unit="kg",
        status=status,
        supplier_id=10,
        supplier_lot_no=f"SUP-{lot_id}",
        received_at=datetime(2026, 12, 1, 9, 0),
    )


def test_bug_001_shipment_blocks_aggregate_negative_inventory():
    """BUG-001: Combined shipment lines for the same lot must not exceed available stock (R-01)."""
    lot = _make_lot(lot_id=1, qty=100.0)
    shipment = Shipment(ship_id=601, customer_id=2001, ship_date=datetime(2026, 12, 5, 10, 0))

    # Each line is <= 100 individually, but combined (60 + 50 = 110) exceeds stock
    shipment.add_line(LotShipmentLine(ship_id=601, lot_id=1, qty=60.0))
    shipment.add_line(LotShipmentLine(ship_id=601, lot_id=1, qty=50.0))

    with pytest.raises(ValueError, match="Aggregate shipment quantity"):
        shipment.dispatch(
            lots_by_id={1: lot},
            serials_by_no={},
            genealogy_links=[],
            first_link_id=1,
        )

    # Confirm dispatch remained atomic and lot quantity was untouched
    assert lot.quantity == 100.0
    assert lot.status == "available"


def test_bug_002_split_and_merge_consume_source_lots():
    """BUG-002: Split and merge must zero out source lot quantities and mark them consumed."""
    # Split test
    parent = _make_lot(lot_id=10, qty=100.0)
    children = [_make_lot(lot_id=11, qty=60.0), _make_lot(lot_id=12, qty=40.0)]

    split_lot(parent, children)
    assert parent.quantity == 0
    assert parent.status == "consumed"

    # Merge test (also verifies MERGE links still record original parent quantities)
    p1 = _make_lot(lot_id=20, qty=30.0)
    p2 = _make_lot(lot_id=21, qty=70.0)
    merged = _make_lot(lot_id=22, qty=100.0)

    links = create_merge_genealogy_links(
        parent_lots=[p1, p2],
        merged_lot=merged,
        first_link_id=1,
        created_at=datetime(2026, 12, 5, 11, 0),
    )

    assert p1.quantity == 0 and p1.status == "consumed"
    assert p2.quantity == 0 and p2.status == "consumed"
    assert [link.qty for link in links] == [30.0, 70.0]


def test_bug_003_genealogy_link_is_immutable_and_supports_corrections():
    """BUG-003: Direct attribute mutation on GenealogyLink must fail; corrections append new links (R-04)."""
    link = GenealogyLink(
        link_id=1,
        link_type="CONSUMPTION",
        parent_lot_id=10,
        child_lot_id=None,
        po_id=100,
        operation_seq=1,
        serial_no=None,
        qty=25.0,
        created_at=datetime(2026, 12, 5, 12, 0),
    )

    # Direct mutation via object reference must raise FrozenInstanceError
    with pytest.raises(FrozenInstanceError):
        link.qty = 999.0  # type: ignore[misc]

    # Corrections must be appended as new CORRECTION links
    ledger = GenealogyLedger([link])
    correction = ledger.record_correction(
        link_id=2,
        reason="Corrected scale reading from 25.0 to 24.5 kg",
        created_at=datetime(2026, 12, 5, 12, 5),
        parent_lot_id=10,
        po_id=100,
        qty=-0.5,
    )

    assert len(ledger) == 2
    assert correction.link_type == "CORRECTION"