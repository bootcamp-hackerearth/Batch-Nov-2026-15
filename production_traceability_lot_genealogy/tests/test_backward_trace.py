"""Tests for the backward trace algorithm."""

from datetime import datetime

from traceability.trace.backward import backward_trace
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def test_backward_trace_from_serial():
    now = datetime(2026, 12, 3, 10, 0)
    lot_101 = _lot_uuid(101)
    lot_102 = _lot_uuid(102)

    genealogy_links = [
        GenealogyLink(
            link_id=_link_uuid(1),
            link_type="CONSUMPTION",
            parent_lot_id=lot_101,
            child_lot_id=None,
            po_id="PO-1",
            operation_seq=1,
            serial_no="S1",
            qty=50,
            created_at=now,
        ),
        GenealogyLink(
            link_id=_link_uuid(2),
            link_type="CONSUMPTION",
            parent_lot_id=lot_102,
            child_lot_id=None,
            po_id="PO-1",
            operation_seq=2,
            serial_no="S1",
            qty=30,
            created_at=now,
        ),
    ]

    result = backward_trace("S1", genealogy_links)

    assert set(result["lots"]) == {lot_101, lot_102}
    assert result["production_orders"] == ["PO-1"]