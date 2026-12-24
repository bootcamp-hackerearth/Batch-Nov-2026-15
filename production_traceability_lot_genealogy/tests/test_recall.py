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


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def _serial_no(seq: str) -> str:
    base = f"PROD-20261203-{seq}"
    return f"{base}-{calculate_check_digit(base)}"


def test_calculate_recall_scope():
    now = datetime(2026, 12, 3, 10, 0)
    l101, l201, l999 = _lot_uuid(101), _lot_uuid(201), _lot_uuid(999)

    genealogy_links = [
        GenealogyLink(_link_uuid(1), "PRODUCTION", l101, l201, "PO-501", 1, None, 50, now),
        GenealogyLink(_link_uuid(2), "OUTPUT", l201, None, "PO-502", 2, "S1001", 50, now),
    ]

    lots = [
        Lot(l101, "ITEM-301", "LOT-101", 100, "KG", "AVAILABLE", "SUP-1", "SUP-101", now),
        Lot(l201, "ITEM-302", "LOT-201", 40, "KG", "AVAILABLE", None, None, now),
        Lot(l999, "ITEM-303", "LOT-999", 25, "KG", "AVAILABLE", None, None, now),
    ]

    shipment_lines = [
        ShipmentLine(ship_id="SHIP-701", serial_no="S1001", lot_id=l201, qty=10),
        ShipmentLine(ship_id="SHIP-702", serial_no="S9999", lot_id=l999, qty=5),
    ]

    shipments = [
        Shipment(ship_id="SHIP-701", customer_id="CUST-801", ship_date=now),
        Shipment(ship_id="SHIP-702", customer_id="CUST-802", ship_date=now),
    ]

    result = calculate_recall_scope(
        start_lot_id=l101,
        genealogy_links=genealogy_links,
        lots=lots,
        shipment_lines=shipment_lines,
        shipments=shipments,
    )

    assert set(result["lots"]) == {l101, l201}
    assert set(result["production_orders"]) == {"PO-501", "PO-502"}
    assert result["serials"] == ["S1001"]
    assert result["shipments"] == ["SHIP-701"]
    assert result["customers"] == ["CUST-801"]
    assert result["in_stock_qty"] == 140


def test_t04_t05_t06_end_to_end_trace_and_recall_isolation():
    """Verify T-04 (backward), T-05 (forward), and T-06 (recall excludes unaffected PO/shipments)."""
    now = datetime(2026, 12, 3, 12, 0)
    lot_a, lot_b, lot_c = _lot_uuid(1), _lot_uuid(2), _lot_uuid(3)
    s1_no = _serial_no("000001")
    s2_no = _serial_no("000002")
    s9_no = _serial_no("000009")

    lots = [
        Lot(lot_a, "ITEM-10", "LOT-A", 20.0, "kg", "available", "SUP-1", "SUP-A", now),
        Lot(lot_b, "ITEM-11", "LOT-B", 50.0, "kg", "available", "SUP-1", "SUP-B", now),
        Lot(lot_c, "ITEM-12", "LOT-C", 35.0, "kg", "available", "SUP-2", "SUP-C", now),
    ]
    serials = [
        Serial(s1_no, "ITEM-100", "PO-101", now, "shipped"),
        Serial(s2_no, "ITEM-100", "PO-101", now, "shipped"),
        Serial(s9_no, "ITEM-100", "PO-102", now, "produced"),
    ]
    links = [
        GenealogyLink(_link_uuid(1), "CONSUMPTION", lot_a, None, "PO-101", 10, None, 30.0, now),
        GenealogyLink(_link_uuid(2), "CONSUMPTION", lot_b, None, "PO-101", 10, None, 40.0, now),
        GenealogyLink(_link_uuid(3), "CONSUMPTION", lot_c, None, "PO-102", 10, None, 15.0, now),
    ]
    shipments = [
        Shipment("SHIP-501", "CUST-901", now),
        Shipment("SHIP-502", "CUST-902", now),
        Shipment("SHIP-503", "CUST-903", now),
    ]
    shipment_lines = [
        ShipmentLine("SHIP-501", s1_no, None, 1.0),
        ShipmentLine("SHIP-502", s2_no, None, 1.0),
    ]

    bwd = backward_trace(s1_no, links, serials=serials)
    assert set(bwd["lots"]) == {lot_a, lot_b}
    assert bwd["production_orders"] == ["PO-101"]

    fwd = forward_trace(lot_a, links, serials=serials, shipment_lines=shipment_lines, shipments=shipments)
    assert fwd["production_orders"] == ["PO-101"]
    assert set(fwd["serials"]) == {s1_no, s2_no}
    assert set(fwd["shipments"]) == {"SHIP-501", "SHIP-502"}
    assert set(fwd["customers"]) == {"CUST-901", "CUST-902"}

    recall = calculate_recall_scope_by_lot_number(
        "LOT-A", links, lots, shipment_lines, shipments, serials=serials
    )
    assert s9_no not in recall["serials"]
    assert "CUST-903" not in recall["customers"]
    assert recall["in_stock_qty"] == 20.0