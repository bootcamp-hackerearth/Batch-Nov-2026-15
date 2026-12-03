
"""Tests for Shipment and ShipmentLine models."""

from datetime import datetime

from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine


def test_shipment_creation():
    """Verify that a shipment is created correctly."""
    ship_date = datetime(2026, 12, 3, 10, 30)

    shipment = Shipment(
        ship_id=501,
        customer_id=1001,
        ship_date=ship_date,
    )

    assert shipment.ship_id == 501
    assert shipment.customer_id == 1001
    assert shipment.ship_date == ship_date


def test_shipment_line_creation():
    """Verify that a shipment line is created correctly."""
    line = ShipmentLine(
        ship_id=501,
        serial_no="FG-2026-0001",
        lot_id=25,
        qty=1,
    )

    assert line.ship_id == 501
    assert line.serial_no == "FG-2026-0001"
    assert line.lot_id == 25
    assert line.qty == 1


def test_shipment_and_line_relationship():
    """Verify that a shipment line references its shipment."""
    shipment = Shipment(
        ship_id=501,
        customer_id=1001,
        ship_date=datetime(2026, 12, 3, 10, 30),
    )

    line = ShipmentLine(
        ship_id=501,
        serial_no="FG-2026-0001",
        lot_id=25,
        qty=1,
    )

    assert line.ship_id == shipment.ship_id
