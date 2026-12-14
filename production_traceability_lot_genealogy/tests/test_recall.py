"""Tests for the recall scope calculation and end-to-end trace queries."""

from datetime import datetime

from traceability.lots.lot import Lot
from traceability.serials.check_digit import calculate_check_digit
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.backward import backward_trace
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLink
from traceability.trace.recall import (
    calculate_recall_scope,
    calculate_recall_scope_by_lot_number,
)


def _serial_no(seq: str) -> str:
    base = f"PROD-20261203-{seq}"
    return f"{base}-{calculate_check_digit(base)}"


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


def test_t04_t05_t06_end_to_end_trace_and_recall_isolation():
    """Verify T-04 (backward), T-05 (forward), and T-06 (recall excludes unaffected PO/shipments)."""
    now = datetime(2026, 12, 3, 12, 0)
    s1_no = _serial_no("000001")
    s2_no = _serial_no("000002")
    s9_no = _serial_no("000009")

    lots = [
        Lot(1, 10, "LOT-A", 20.0, "kg", "available", 1, "SUP-A", now),
        Lot(2, 11, "LOT-B", 50.0, "kg", "available", 1, "SUP-B", now),
        Lot(3, 12, "LOT-C", 35.0, "kg", "available", 2, "SUP-C", now),
    ]
    serials = [
        Serial(s1_no, 100, 101, now, "shipped"),
        Serial(s2_no, 100, 101, now, "shipped"),
        Serial(s9_no, 100, 102, now, "produced"),  # Uses Lot C in PO 102, unshipped
    ]
    links = [
        GenealogyLink(1, "CONSUMPTION", 1, None, 101, 10, None, 30.0, now),
        GenealogyLink(2, "CONSUMPTION", 2, None, 101, 10, None, 40.0, now),
        GenealogyLink(3, "CONSUMPTION", 3, None, 102, 10, None, 15.0, now),
    ]
    shipments = [
        Shipment(501, 901, now),
        Shipment(502, 902, now),
        Shipment(503, 903, now),  # Customer C3 unrelated to Lot A
    ]
    shipment_lines = [
        ShipmentLine(501, s1_no, None, 1.0),
        ShipmentLine(502, s2_no, None, 1.0),
    ]

    # T-04: Backward trace from S1 returns Lots A (1), B (2) and PO 101
    bwd = backward_trace(s1_no, links, serials=serials)
    assert set(bwd["lots"]) == {1, 2}
    assert bwd["production_orders"] == [101]

    # T-05: Forward trace from Lot A returns PO 101, S1, S2, Shipments 501/502, Customers 901/902
    fwd = forward_trace(1, links, serials=serials, shipment_lines=shipment_lines, shipments=shipments)
    assert fwd["production_orders"] == [101]
    assert set(fwd["serials"]) == {s1_no, s2_no}
    assert set(fwd["shipments"]) == {501, 502}
    assert set(fwd["customers"]) == {901, 902}

    # T-06: Recall of LOT-A excludes S9 (PO 102) and Customer 903; in_stock_qty is 20.0
    recall = calculate_recall_scope_by_lot_number(
        "LOT-A", links, lots, shipment_lines, shipments, serials=serials
    )
    assert s9_no not in recall["serials"]
    assert 903 not in recall["customers"]
    assert recall["in_stock_qty"] == 20.0