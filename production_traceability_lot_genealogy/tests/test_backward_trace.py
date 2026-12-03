"""Tests for the backward trace algorithm."""

from datetime import datetime

from traceability.trace.backward import backward_trace
from traceability.trace.genealogy_link import GenealogyLink


def test_backward_trace_from_serial():
    now = datetime(2026, 12, 3, 10, 0)

    genealogy_links = [
        GenealogyLink(
            link_id=1,
            link_type="CONSUMPTION",
            parent_lot_id=101,
            child_lot_id=None,
            po_id=1,
            operation_seq=1,
            serial_no="S1",
            qty=50,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="CONSUMPTION",
            parent_lot_id=102,
            child_lot_id=None,
            po_id=1,
            operation_seq=2,
            serial_no="S1",
            qty=30,
            created_at=now,
        ),
    ]

    result = backward_trace("S1", genealogy_links)

    assert set(result["lots"]) == {101, 102}
    assert result["production_orders"] == [1]
