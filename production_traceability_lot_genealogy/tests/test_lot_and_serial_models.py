"""Tests for Lot and Serial models."""

from datetime import datetime

import pytest

from traceability.lots.lot import Lot
from traceability.serials.serial import Serial


def test_create_valid_lot():
    lot = Lot(
        lot_id=101,
        item_id=201,
        lot_number="SUP-LOT-001",
        quantity=100,
        unit="KG",
        status="available",
        supplier_id=301,
        supplier_lot_no="SUP-LOT-001",
        received_at=datetime(2026, 12, 3),
    )

    assert lot.lot_id == 101
    assert lot.quantity == 100
    assert lot.status == "available"


def test_lot_rejects_negative_quantity():
    with pytest.raises(ValueError, match="negative"):
        Lot(
            101, 201, "LOT-001", -10, "KG",
            "available", 301, "SUP-001",
            datetime(2026, 12, 3),
        )


def test_lot_rejects_invalid_status():
    with pytest.raises(ValueError, match="Invalid lot status"):
        Lot(
            101, 201, "LOT-001", 100, "KG",
            "unknown", 301, "SUP-001",
            datetime(2026, 12, 3),
        )


def test_lot_rejects_empty_lot_number():
    with pytest.raises(ValueError, match="Lot number"):
        Lot(
            101, 201, " ", 100, "KG",
            "available", 301, "SUP-001",
            datetime(2026, 12, 3),
        )


def test_create_valid_serial():
    serial = Serial(
        serial_no="ITEM01-20261203-000123-3",
        item_id=201,
        po_id=501,
        produced_at=datetime(2026, 12, 3),
        status="AVAILABLE",
    )

    assert serial.serial_no == "ITEM01-20261203-000123-3"
    assert serial.item_id == 201


def test_serial_rejects_wrong_check_digit():
    with pytest.raises(ValueError, match="Invalid serial"):
        Serial(
            serial_no="ITEM01-20261203-000123-4",
            item_id=201,
            po_id=501,
            produced_at=datetime(2026, 12, 3),
            status="AVAILABLE",
        )


def test_serial_rejects_invalid_item_id():
    with pytest.raises(ValueError, match="Item ID"):
        Serial(
            serial_no="ITEM01-20261203-000123-3",
            item_id=0,
            po_id=501,
            produced_at=datetime(2026, 12, 3),
            status="AVAILABLE",
        )


def test_serial_rejects_invalid_production_order_id():
    with pytest.raises(ValueError, match="Production order ID"):
        Serial(
            serial_no="ITEM01-20261203-000123-3",
            item_id=201,
            po_id=0,
            produced_at=datetime(2026, 12, 3),
            status="AVAILABLE",
        )