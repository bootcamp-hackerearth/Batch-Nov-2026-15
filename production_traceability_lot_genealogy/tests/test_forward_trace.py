from datetime import datetime
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLink


def test_forward_trace_from_parent_lot():
    now = datetime(2026, 12, 3, 10, 0)

    genealogy_links = [
        # Lot 101 is used to produce downstream lot 201.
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

        # Lot 201 is used to produce serial S1001.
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

    result = forward_trace(101, genealogy_links)

    assert set(result["lots"]) == {101, 201}
    assert set(result["production_orders"]) == {501, 502}
    assert result["serials"] == ["S1001"]