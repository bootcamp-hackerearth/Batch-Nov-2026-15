"""Tests for Lot and ProductionOrder models."""

from datetime import datetime

from traceability.lots.lot import Lot
from traceability.production.production_order import ProductionOrder


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def test_lot_creation():
    received_time = datetime(2026, 12, 3, 10, 30)
    lot_1 = _lot_uuid(1)

    lot = Lot(
        lot_id=lot_1,
        item_id="ITEM-101",
        lot_number="LOT-2026-001",
        quantity=500,
        unit="pcs",
        status="available",
        supplier_id="SUP-10",
        supplier_lot_no="SUP-LOT-55",
        received_at=received_time,
    )

    assert lot.lot_id == lot_1
    assert lot.item_id == "ITEM-101"
    assert lot.lot_number == "LOT-2026-001"
    assert lot.quantity == 500
    assert lot.unit == "pcs"
    assert lot.status == "available"
    assert lot.supplier_id == "SUP-10"
    assert lot.supplier_lot_no == "SUP-LOT-55"
    assert lot.received_at == received_time


def test_production_order_creation():
    order = ProductionOrder(
        po_id="PO-1",
        item_id="ITEM-201",
        qty_planned=100,
        qty_good=0,
        started_at=None,
        finished_at=None,
    )

    assert order.po_id == "PO-1"
    assert order.item_id == "ITEM-201"
    assert order.qty_planned == 100
    assert order.qty_good == 0
    assert order.started_at is None
    assert order.finished_at is None