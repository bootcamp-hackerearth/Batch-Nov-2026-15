"""Tests for the recall scope calculation."""

from datetime import datetime
from traceability.lots.lot import Lot
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.genealogy_link import GenealogyLink
from traceability.trace.recall import calculate_recall_scope


def test_calculate_recall_scope():
    now = datetime(2026, 12, 3, 10, 0)

    genealogy_links = [
        GenealogyLink(
            link_id=1,
            link_type="PRODUCTION",
            parent_lot_id=101,
            child_lot_id=201,
            po_id=501,
            operation_seq=1,
            serial_no=None,
            qty=50,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="OUTPUT",
            parent_lot_id=201,
            child_lot_id=None,
            po_id=502,
            operation_seq=2,
            serial_no="S1001",
            qty=50,
            created_at=now,
        ),
    ]

    lots = [
        Lot(
            lot_id=101,
            item_id=301,
            lot_number="LOT-101",
            quantity=100,
            unit="KG",
            status="AVAILABLE",
            supplier_id=1,
            supplier_lot_no="SUP-101",
            received_at=now,
        ),
        Lot(
            lot_id=201,
            item_id=302,
            lot_number="LOT-201",
            quantity=40,
            unit="KG",
            status="AVAILABLE",
            supplier_id=None,
            supplier_lot_no=None,
            received_at=now,
        ),
        Lot(
            lot_id=999,
            item_id=303,
            lot_number="LOT-999",
            quantity=25,
            unit="KG",
            status="AVAILABLE",
            supplier_id=None,
            supplier_lot_no=None,
            received_at=now,
        ),
    ]

    shipment_lines = [
        ShipmentLine(
            ship_id=701,
            serial_no="S1001",
            lot_id=201,
            qty=10,
        ),
        ShipmentLine(
            ship_id=702,
            serial_no="S9999",
            lot_id=999,
            qty=5,
        ),
    ]

    shipments = [
        Shipment(
            ship_id=701,
            customer_id=801,
            ship_date=now,
        ),
        Shipment(
            ship_id=702,
            customer_id=802,
            ship_date=now,
        ),
    ]

    result = calculate_recall_scope(
        start_lot_id=101,
        genealogy_links=genealogy_links,
        lots=lots,
        shipment_lines=shipment_lines,
        shipments=shipments,
    )

    assert set(result["lots"]) == {101, 201}
    assert set(result["production_orders"]) == {501, 502}
    assert result["serials"] == ["S1001"]
    assert result["shipments"] == [701]
    assert result["customers"] == [801]

    # Both affected lots are AVAILABLE: 100 + 40 = 140.
    assert result["in_stock_qty"] == 140