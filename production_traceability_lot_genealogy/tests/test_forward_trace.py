from datetime import datetime

from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def test_forward_trace_from_parent_lot():
    now = datetime(2026, 12, 3, 10, 0)
    lot_101 = _lot_uuid(101)
    lot_201 = _lot_uuid(201)

    genealogy_links = [
        GenealogyLink(
            link_id=_link_uuid(1),
            link_type="PRODUCTION",
            parent_lot_id=lot_101,
            child_lot_id=lot_201,
            po_id="PO-501",
            operation_seq=1,
            serial_no=None,
            qty=50,
            created_at=now,
        ),
        GenealogyLink(
            link_id=_link_uuid(2),
            link_type="OUTPUT",
            parent_lot_id=lot_201,
            child_lot_id=None,
            po_id="PO-502",
            operation_seq=2,
            serial_no="S1001",
            qty=50,
            created_at=now,
        ),
    ]

    result = forward_trace(lot_101, genealogy_links)

    assert set(result["lots"]) == {lot_101, lot_201}
    assert set(result["production_orders"]) == {"PO-501", "PO-502"}
    assert result["serials"] == ["S1001"]