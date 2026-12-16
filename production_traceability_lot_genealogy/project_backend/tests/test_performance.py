
import time
import pytest

from extensions import db
from services.trace_service import get_backward_trace
from models.lot import Lot
from models.genealogy_link import GenealogyLink
from decimal import Decimal


@pytest.mark.performance
def test_backward_trace_performance(client):
    total_links = 1000

    # Create test lots
    lots = [
        Lot(
            lot_id=f"PERF-{i}",
            item_id="PERF-001",
            lot_number=f"LOT-{i}",
            quantity=Decimal("100.000"),
            unit="kg",
            status="available",
            supplier_id="SUP-001"
        )
        for i in range(total_links + 1)
    ]

    db.session.add_all(lots)
    db.session.flush()

    # Create genealogy links
    links = [
        GenealogyLink(
            link_type="split",
            parent_lot_id=f"PERF-{i}",
            child_lot_id=f"PERF-{i + 1}",
            qty=Decimal("10.000"),
            reason="Performance test"
        )
        for i in range(total_links)
    ]

    db.session.add_all(links)
    db.session.commit()

    start = time.perf_counter()

    result = get_backward_trace(f"PERF-{total_links}")

    elapsed = time.perf_counter() - start

    assert len(result["genealogy_links"]) == total_links
    assert elapsed <= 300

    print(f"\nLinks tested: {total_links}")
    print(f"Execution time: {elapsed:.4f} seconds")
