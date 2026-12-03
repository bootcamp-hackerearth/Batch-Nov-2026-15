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


def _valid_serial(seq: str) -> str:
    base = f"PROD-20261203-{seq}"
    return f"{base}-{calculate_check_digit(base)}"


def test_r04_append_only_genealogy_and_correction_reason():
    """Verify R-04: genealogy links cannot be edited/deleted; corrections require a reason."""
    now = datetime(2026, 12, 3, 14, 0)
    original = GenealogyLink(1, "CONSUMPTION", 10, None, 100, 1, None, 25.0, now)
    ledger = GenealogyLedger([original])

    # Editing or deleting is blocked
    with pytest.raises(ImmutableGenealogyError):
        ledger.update(1, qty=30.0)

    with pytest.raises(ImmutableGenealogyError):
        ledger.delete(1)

    with pytest.raises(ImmutableGenealogyError):
        ledger.append(original)

    # Correction without reason fails
    with pytest.raises(ValueError, match="reason"):
        ledger.record_correction(link_id=2, reason="   ", created_at=now, parent_lot_id=10, qty=-5.0)

    # Correction with valid reason appends a new link while keeping original intact
    corr = ledger.record_correction(
        link_id=2,
        reason="Scale calibration adjustment",
        created_at=now,
        parent_lot_id=10,
        po_id=100,
        qty=-5.0,
    )
    assert len(ledger) == 2
    assert corr.link_type == "CORRECTION"
    assert corr.reason == "Scale calibration adjustment"


def test_r05_no_silent_pruning_and_r06_recall_exclusion():
    """Verify R-05 (every downstream path traversed) and R-06 (unaffected lots excluded)."""
    now = datetime(2026, 12, 3, 14, 30)
    s1 = _valid_serial("000011")
    s2 = _valid_serial("000012")
    s3 = _valid_serial("000013")

    lots = [
        Lot(1, 50, "LOT-1", 15.0, "kg", "available", 1, "SUP-1", now),
        Lot(2, 51, "LOT-2", 10.0, "kg", "available", 1, "SUP-2", now),
        Lot(9, 52, "LOT-9", 99.0, "kg", "available", 2, "SUP-9", now),  # Unrelated lot
    ]
    serials = [
        Serial(s1, 200, 301, now, "shipped"),
        Serial(s2, 200, 302, now, "shipped"),
        Serial(s3, 200, 399, now, "shipped"),  # Produced from unrelated Lot 9
    ]
    links = [
        GenealogyLink(1, "SPLIT", 1, 2, None, 0, None, 20.0, now),
        GenealogyLink(2, "CONSUMPTION", 1, None, 301, 1, None, 10.0, now),
        GenealogyLink(3, "CONSUMPTION", 2, None, 302, 1, None, 10.0, now),
        GenealogyLink(4, "CONSUMPTION", 9, None, 399, 1, None, 10.0, now),
    ]
    shipments = [Shipment(601, 701, now), Shipment(602, 702, now), Shipment(699, 799, now)]
    lines = [
        ShipmentLine(601, s1, None, 1.0),
        ShipmentLine(602, s2, None, 1.0),
        ShipmentLine(699, s3, None, 1.0),
    ]

    # R-05: Both branches from Lot 1 (PO 301 -> S1 -> 601 and Lot 2 -> PO 302 -> S2 -> 602) are traversed
    fwd = forward_trace(1, links, serials=serials, shipment_lines=lines, shipments=shipments)
    assert set(fwd["serials"]) == {s1, s2}
    assert set(fwd["shipments"]) == {601, 602}

    # R-06: Recall of Lot 1 excludes Lot 9, S3, Shipment 699, Customer 799
    recall = calculate_recall_scope(1, links, lots, lines, shipments, serials=serials)
    assert 9 not in recall["lots"]
    assert s3 not in recall["serials"]
    assert 699 not in recall["shipments"]
    assert 799 not in recall["customers"]
    assert recall["in_stock_qty"] == 25.0


def test_r07_trace_timeout_sla():
    """Verify R-07: trace query raises TraceTimeoutError if SLA threshold is exceeded."""
    now = datetime(2026, 12, 3, 15, 0)
    links = [GenealogyLink(i, "SPLIT", i, i + 1, None, 0, None, 10.0, now) for i in range(1, 200)]

    with pytest.raises(TraceTimeoutError, match="exceeded SLA limit"):
        forward_trace(1, links, timeout_seconds=1e-9)

    with pytest.raises(TraceTimeoutError, match="exceeded SLA limit"):
        backward_trace(200, links, timeout_seconds=1e-9)


def test_r08_and_t07_check_digit_mandatory_at_registration():
    """Verify R-08 & T-07: serial registration rejects missing or invalid check digits."""
    now = datetime(2026, 12, 3, 15, 30)

    # Missing check digit
    with pytest.raises(ValueError, match="check digit"):
        Serial("PROD-20261203-000001", item_id=10, po_id=100, produced_at=now, status="produced")

    # Wrong check digit
    valid = _valid_serial("000001")
    wrong_digit = "0" if valid[-1] != "0" else "1"
    tampered = f"{valid[:-1]}{wrong_digit}"
    with pytest.raises(ValueError, match="check digit"):
        Serial(tampered, item_id=10, po_id=100, produced_at=now, status="produced")