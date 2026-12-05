import pytest

from traceability.production.consume import consume_lot
from traceability.production.orders import (
    complete_production_order,
    create_production_order,
    start_production_order,
)
from traceability.trace.backward import trace_backward


def test_t05_production_order_consume_and_backward_trace(factory_genealogy_state):
    orders = {}
    created = create_production_order(orders, "PO-2026-01", "GEAR-X", 50.0)
    assert created["status"] == "planned"

    started = start_production_order(orders, "PO-2026-01")
    assert started["status"] == "in_progress"

    completed = complete_production_order(orders, "PO-2026-01", 48.0)
    assert completed["status"] == "completed"
    assert completed["qty_good"] == 48.0

    lots = {"LOT-001": {"lot_id": "LOT-001", "qty": 100.0, "status": "available"}}
    link = consume_lot(lots, "LOT-001", "FIN-501", 40.0, "PO-2026-01")
    assert lots["LOT-001"]["qty"] == 60.0
    assert link["po_id"] == "PO-2026-01"

    with pytest.raises(ValueError, match="422"):
        consume_lot(lots, "LOT-001", "FIN-501", 99.0, "PO-2026-01")

    upstream = list(trace_backward("FIN-501", factory_genealogy_state["genealogy_links"]))
    assert [edge["parent_lot_id"] for edge in upstream] == ["LOT-001-S1", "LOT-001"]
    assert trace_backward.last_stats["items_yielded"] == 2  # type: ignore[attr-defined]