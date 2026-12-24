"""Tests for Serial and GenealogyLink models."""

from datetime import datetime

from traceability.serials.serial import Serial
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def test_serial_creation():
    """Verify that a finished-goods serial is created correctly."""
    produced_time = datetime(2026, 12, 3, 10, 30)

    serial = Serial(
        serial_no="FG01-20261203-000001-8",
        item_id="ITEM-201",
        po_id="PO-1",
        produced_at=produced_time,
        status="PRODUCED",
    )

    assert serial.serial_no == "FG01-20261203-000001-8"
    assert serial.item_id == "ITEM-201"
    assert serial.po_id == "PO-1"
    assert serial.produced_at == produced_time
    assert serial.status == "PRODUCED"


def test_genealogy_link_creation():
    """Verify that a genealogy relationship is created correctly."""
    created_time = datetime(2026, 12, 3, 10, 45)
    lnk_1, l10, l20 = _link_uuid(1), _lot_uuid(10), _lot_uuid(20)

    link = GenealogyLink(
        link_id=lnk_1,
        link_type="CONSUMPTION",
        parent_lot_id=l10,
        child_lot_id=l20,
        po_id="PO-1",
        operation_seq=1,
        serial_no=None,
        qty=50,
        created_at=created_time,
    )

    assert link.link_id == lnk_1
    assert link.link_type == "CONSUMPTION"
    assert link.parent_lot_id == l10
    assert link.child_lot_id == l20
    assert link.po_id == "PO-1"
    assert link.operation_seq == 1
    assert link.serial_no is None
    assert link.qty == 50
    assert link.created_at == created_time


def test_genealogy_link_optional_fields():
    """Verify that optional genealogy fields accept None (including operation_seq)."""
    l20 = _lot_uuid(20)

    link = GenealogyLink(
        link_id=_link_uuid(2),
        link_type="PRODUCTION",
        parent_lot_id=None,
        child_lot_id=l20,
        po_id="PO-1",
        operation_seq=None,
        serial_no=None,
        qty=100,
        created_at=datetime(2026, 12, 3, 11, 0),
    )

    assert link.parent_lot_id is None
    assert link.serial_no is None
    assert link.operation_seq is None
    assert link.child_lot_id == l20