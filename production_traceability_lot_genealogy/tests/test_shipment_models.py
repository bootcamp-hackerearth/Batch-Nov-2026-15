"""Tests for Shipment and ShipmentLine models (F-05)."""

from datetime import datetime
import pytest

from traceability.lots.lot import Lot
from traceability.serials.check_digit import calculate_check_digit
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import (
    LotShipmentLine,
    SerializedShipmentLine,
    ShipmentLine,
)
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def _make_valid_serial_no(prefix: str = "PROD", date_str: str = "20261203", seq: str = "000001") -> str:
    base = f"{prefix}-{date_str}-{seq}"
    return f"{base}-{calculate_check_digit(base)}"


def test_shipment_creation():
    """Verify that a shipment is created correctly."""
    ship_date = datetime(2026, 12, 3, 10, 30)

    shipment = Shipment(
        ship_id="SHIP-501",
        customer_id="CUST-1001",
        ship_date=ship_date,
    )

    assert shipment.ship_id == "SHIP-501"
    assert shipment.customer_id == "CUST-1001"
    assert shipment.ship_date == ship_date


def test_shipment_line_creation():
    """Verify that a shipment line is created correctly."""
    lot_25 = _lot_uuid(25)
    line = ShipmentLine(
        ship_id="SHIP-501",
        serial_no="FG-2026-0001",
        lot_id=lot_25,
        qty=1,
    )

    assert line.ship_id == "SHIP-501"
    assert line.serial_no == "FG-2026-0001"
    assert line.lot_id == lot_25
    assert line.qty == 1


def test_shipment_and_line_relationship():
    """Verify that a shipment line references its shipment."""
    shipment = Shipment(
        ship_id="SHIP-501",
        customer_id="CUST-1001",
        ship_date=datetime(2026, 12, 3, 10, 30),
    )

    line = ShipmentLine(
        ship_id="SHIP-501",
        serial_no="FG-2026-0001",
        lot_id=_lot_uuid(25),
        qty=1,
    )

    assert line.ship_id == shipment.ship_id


def test_serialized_shipment_dispatch_creates_genealogy_link():
    """Verify F-05: shipping a serial links it to PO/lots and marks status shipped."""
    ship_date = datetime(2026, 12, 3, 14, 0)
    serial_no = _make_valid_serial_no()
    lot_10 = _lot_uuid(10)
    link_2 = _link_uuid(2)

    lot = Lot(
        lot_id=lot_10,
        item_id="ITEM-1",
        lot_number="LOT-010",
        quantity=100.0,
        unit="kg",
        status="available",
        supplier_id="SUP-1",
        supplier_lot_no="SUP-10",
        received_at=datetime(2026, 12, 1, 9, 0),
    )
    serial = Serial(
        serial_no=serial_no,
        item_id="ITEM-100",
        po_id="PO-200",
        produced_at=datetime(2026, 12, 2, 12, 0),
        status="produced",
    )
    consume_link = GenealogyLink(
        link_id=_link_uuid(1),
        link_type="CONSUMPTION",
        parent_lot_id=lot_10,
        child_lot_id=None,
        po_id="PO-200",
        operation_seq=10,
        serial_no=None,
        qty=25.0,
        created_at=datetime(2026, 12, 2, 11, 0),
    )

    shipment = Shipment(ship_id="SHIP-502", customer_id="CUST-1002", ship_date=ship_date)
    shipment.add_line(SerializedShipmentLine(ship_id="SHIP-502", serial_no=serial_no))

    ship_links = shipment.dispatch(
        lots_by_id={lot_10: lot},
        serials_by_no={serial_no: serial},
        genealogy_links=[consume_link],
        link_ids=[link_2],
    )

    assert serial.status == "shipped"
    assert len(ship_links) == 1
    assert ship_links[0].link_id == link_2
    assert ship_links[0].link_type == "SHIP"
    assert ship_links[0].serial_no == serial_no


def test_lot_shipment_dispatch_updates_quantity():
    """Verify F-05: shipping a lot reduces available quantity and creates SHIP link."""
    ship_date = datetime(2026, 12, 3, 15, 0)
    lot_11 = _lot_uuid(11)
    link_10 = _link_uuid(10)

    lot = Lot(
        lot_id=lot_11,
        item_id="ITEM-2",
        lot_number="LOT-011",
        quantity=50.0,
        unit="pcs",
        status="available",
        supplier_id="SUP-1",
        supplier_lot_no="SUP-11",
        received_at=datetime(2026, 12, 1, 9, 0),
    )

    shipment = Shipment(ship_id="SHIP-503", customer_id="CUST-1003", ship_date=ship_date)
    shipment.add_line(LotShipmentLine(ship_id="SHIP-503", lot_id=lot_11, qty=20.0))

    ship_links = shipment.dispatch(
        lots_by_id={lot_11: lot},
        serials_by_no={},
        genealogy_links=[],
        link_ids=[link_10],
    )

    assert lot.quantity == 30.0
    assert ship_links[0].link_id == link_10
    assert ship_links[0].child_lot_id is None
    assert ship_links[0].parent_lot_id == lot_11
    assert ship_links[0].qty == 20.0


def test_shipment_rejects_held_lot_and_unlinked_serial():
    """Verify R-02 and F-05 validation errors during dispatch."""
    ship_date = datetime(2026, 12, 3, 16, 0)
    serial_no = _make_valid_serial_no(seq="000002")
    lot_12 = _lot_uuid(12)

    held_lot = Lot(
        lot_id=lot_12,
        item_id="ITEM-3",
        lot_number="LOT-012",
        quantity=40.0,
        unit="kg",
        status="hold",
        supplier_id="SUP-1",
        supplier_lot_no="SUP-12",
        received_at=datetime(2026, 12, 1, 9, 0),
    )
    serial = Serial(
        serial_no=serial_no,
        item_id="ITEM-100",
        po_id="PO-201",
        produced_at=datetime(2026, 12, 2, 12, 0),
        status="produced",
    )

    s1 = Shipment(ship_id="SHIP-504", customer_id="CUST-1004", ship_date=ship_date)
    s1.add_line(LotShipmentLine(ship_id="SHIP-504", lot_id=lot_12, qty=10.0))
    with pytest.raises(ValueError, match="on hold"):
        s1.dispatch(lots_by_id={lot_12: held_lot}, serials_by_no={}, genealogy_links=[])

    s2 = Shipment(ship_id="SHIP-505", customer_id="CUST-1004", ship_date=ship_date)
    s2.add_line(SerializedShipmentLine(ship_id="SHIP-505", serial_no=serial_no))
    with pytest.raises(ValueError, match="not linked to any consumed component lots"):
        s2.dispatch(lots_by_id={}, serials_by_no={serial_no: serial}, genealogy_links=[])