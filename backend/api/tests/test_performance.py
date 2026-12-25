import os
import time
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest

from api import create_app, db
from api.models import Lot, ProductionOrder, GenealogyLink


@pytest.mark.skipif(
    os.getenv("RUN_PERFORMANCE_TESTS") != "1",
    reason="Performance tests are run separately",
)
def test_forward_trace_with_one_million_genealogy_links(tmp_path):
    database_path = tmp_path / "performance_test.db"

    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}",
    })

    with app.app_context():
        db.create_all()

        # Create one target lot and 1,000 unrelated lots.
        lots = [
            Lot(
                item_id="ITEM-PERF",
                lot_number=f"PERF-LOT-{i}",
                quantity=100,
                unit="kg",
                status="available",
                received_at=datetime.now(timezone.utc),
            )
            for i in range(1001)
        ]

        order = ProductionOrder(
            po_id="PO-PERF",
            item_id="ITEM-PERF",
            qty_planned=100,
            qty_good=0,
        )

        db.session.add_all(lots)
        db.session.add(order)
        db.session.flush()

        target_lot_id = lots[0].lot_id
        unrelated_lot_ids = [lot.lot_id for lot in lots[1:]]

        db.session.commit()

        # Generate one million links in batches of 10,000.
        total_links = 1_000_000
        batch_size = 10_000
        start_date = datetime.now(timezone.utc) - timedelta(days=365)

        link_table = GenealogyLink.__table__

        for batch_start in range(0, total_links, batch_size):
            batch = []

            for i in range(
                batch_start,
                min(batch_start + batch_size, total_links),
            ):
                if i == 0:
                    parent_id = target_lot_id
                    po_id = "PO-PERF"
                else:
                    parent_id = unrelated_lot_ids[
                        i % len(unrelated_lot_ids)
                    ]
                    po_id = None

                created_at = start_date + timedelta(
                    days=i % 365
                )

                batch.append({
                    "link_id": str(uuid.UUID(int=i + 1)),
                    "link_type": "consume",
                    "parent_lot_id": parent_id,
                    "child_lot_id": None,
                    "po_id": po_id,
                    "operation_seq": None,
                    "serial_no": None,
                    "qty": 1,
                    "created_at": created_at,
                })

            db.session.execute(link_table.insert(), batch)
            db.session.commit()

        # Measure the actual forward trace API response time.
        client = app.test_client()

        start_time = time.perf_counter()

        response = client.get(
            f"/api/v1/trace/forward?lot={target_lot_id}"
        )

        elapsed_seconds = time.perf_counter() - start_time

        assert response.status_code == 200
        assert "PO-PERF" in response.get_json()["production_orders"]
        assert elapsed_seconds < 300, (
            f"Trace took {elapsed_seconds:.2f} seconds; "
            "expected under 300 seconds."
        )

        print(
            f"\nDataset: {total_links:,} genealogy links"
            f"\nPeriod: 12 months"
            f"\nTrace response time: {elapsed_seconds:.2f} seconds"
        )

        db.session.remove()
        db.drop_all()
