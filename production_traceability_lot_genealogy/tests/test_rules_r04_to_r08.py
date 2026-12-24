"""Tests enforcing Business Rules R-04, R-05, R-06, R-07, and R-08 (including T-07)."""

from datetime import datetime
import pytest

from traceability.lots.lot import Lot
from traceability.serials.check_digit import calculate_check_digit
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.backward import TraceTimeoutError, backward_trace
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import (
    GenealogyLedger,
    GenealogyLink,
    ImmutableGenealogyError,
)
from traceability.trace.recall import calculate_recall_scope


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def _valid_serial(seq: str) -> str:
    base = f"PROD-20261203-{seq}"
    return f"{base}-{calculate_check_digit(base)}"


def test_r04_append_only_genealogy_and_correction_reason():
    """Verify R-04: genealogy links cannot be edited/deleted; corrections require a reason."""
    now = datetime(2026, 12, 3, 14, 0)
    lot_10 = _lot_uuid(10)
    lnk_1 = _link_uuid(1)
    lnk_2 = _link_uuid(2)
    original = GenealogyLink(lnk_1, "CONSUMPTION", lot_10, None, "PO-100", 1, None, 25.0, now)
    ledger = GenealogyLedger([original])

    with pytest.raises(ImmutableGenealogyError):
        ledger.update(lnk_1, qty=30.0)

    with pytest.raises(ImmutableGenealogyError):
        ledger.delete(lnk_1)

    with pytest.raises(ImmutableGenealogyError):
        ledger.append(original)

    with pytest.raises(ValueError, match="reason"):
        ledger.record_correction(reason="   ", created_at=now, link_id=lnk_2, parent_lot_id=lot_10, qty=-5.0)

    corr = ledger.record_correction(
        reason="Scale calibration adjustment",
        created_at=now,
        link_id=lnk_2,
        parent_lot_id=lot_10,
        po_id="PO-100",
        qty=-5.0,
    )
    assert len(ledger) == 2
    assert corr.link_type == "CORRECTION"
    assert corr.reason == "Scale calibration adjustment"


def test_r05_no_silent_pruning_and_r06_recall_exclusion():
    """Verify R-05 (every downstream path traversed) and R-06 (unaffected lots excluded)."""
    now = datetime(2026, 12, 3, 14, 30)
    l1, l2, l9 = _lot_uuid(1), _lot_uuid(2), _lot_uuid(9)
    s1 = _valid_serial("000011")
    s2 = _valid_serial("000012")
    s3 = _valid_serial("000013")

    lots = [
        Lot(l1, "ITEM-50", "LOT-1", 15.0, "kg", "available", "SUP-1", "SUP-1", now),
        Lot(l2, "ITEM-51", "LOT-2", 10.0, "kg", "available", "SUP-1", "SUP-2", now),
        Lot(l9, "ITEM-52", "LOT-9", 99.0, "kg", "available", "SUP-2", "SUP-9", now),
    ]
    serials = [
        Serial(s1, "ITEM-200", "PO-301", now, "shipped"),
        Serial(s2, "ITEM-200", "PO-302", now, "shipped"),
        Serial(s3, "ITEM-200", "PO-399", now, "shipped"),
    ]
    links = [
        GenealogyLink(_link_uuid(1), "SPLIT", l1, l2, None, None, None, 20.0, now),
        GenealogyLink(_link_uuid(2), "CONSUMPTION", l1, None, "PO-301", 1, None, 10.0, now),
        GenealogyLink(_link_uuid(3), "CONSUMPTION", l2, None, "PO-302", 1, None, 10.0, now),
        GenealogyLink(_link_uuid(4), "CONSUMPTION", l9, None, "PO-399", 1, None, 10.0, now),
    ]
    shipments = [
        Shipment("SHIP-601", "CUST-701", now),
        Shipment("SHIP-602", "CUST-702", now),
        Shipment("SHIP-699", "CUST-799", now),
    ]
    lines = [
        ShipmentLine("SHIP-601", s1, None, 1.0),
        ShipmentLine("SHIP-602", s2, None, 1.0),
        ShipmentLine("SHIP-699", s3, None, 1.0),
    ]

    fwd = forward_trace(l1, links, serials=serials, shipment_lines=lines, shipments=shipments)
    assert set(fwd["serials"]) == {s1, s2}
    assert set(fwd["shipments"]) == {"SHIP-601", "SHIP-602"}

    recall = calculate_recall_scope(l1, links, lots, lines, shipments, serials=serials)
    assert l9 not in recall["lots"]
    assert s3 not in recall["serials"]
    assert "SHIP-699" not in recall["shipments"]
    assert "CUST-799" not in recall["customers"]
    assert recall["in_stock_qty"] == 25.0


def test_r07_trace_timeout_sla():
    """Verify R-07: trace query raises TraceTimeoutError if SLA threshold is exceeded."""
    now = datetime(2026, 12, 3, 15, 0)
    links = [
        GenealogyLink(_link_uuid(i), "SPLIT", _lot_uuid(i), _lot_uuid(i + 1), None, None, None, 10.0, now)
        for i in range(1, 200)
    ]

    with pytest.raises(TraceTimeoutError, match="exceeded SLA limit"):
        forward_trace(_lot_uuid(1), links, timeout_seconds=1e-9)

    with pytest.raises(TraceTimeoutError, match="exceeded SLA limit"):
        backward_trace(_lot_uuid(200), links, timeout_seconds=1e-9)


def test_r08_and_t07_check_digit_mandatory_at_registration():
    """Verify R-08 & T-07: serial registration rejects missing or invalid check digits."""
    now = datetime(2026, 12, 3, 15, 30)

    with pytest.raises(ValueError, match="check digit"):
        Serial("PROD-20261203-000001", item_id="ITEM-10", po_id="PO-100", produced_at=now, status="produced")

    valid = _valid_serial("000001")
    wrong_digit = "0" if valid[-1] != "0" else "1"
    tampered = f"{valid[:-1]}{wrong_digit}"
    with pytest.raises(ValueError, match="check digit"):
        Serial(tampered, item_id="ITEM-10", po_id="PO-100", produced_at=now, status="produced")