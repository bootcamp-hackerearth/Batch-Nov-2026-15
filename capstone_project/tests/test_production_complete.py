
import pytest

from decimal import Decimal
from datetime import datetime, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from database import Base
from lots.lot import Lot
from production.orders import ProductionOrder
from production.complete import complete_production
from trace.geneaology import GenealogyLink
from serials.serial import Serial


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(bind=engine)

    with TestingSession() as db:
        order = ProductionOrder(
            po_id=101,
            item_id=1,
            qty_planned=Decimal("100.00"),
            qty_good=Decimal("0.00"),
            started_at=datetime.now(timezone.utc),
            finished_at=None
        )

        db.add(order)
        db.commit()

        yield db, order

    engine.dispose()


def test_successful_production_completion(session):
    db, order = session

    result = complete_production(
        db,
        production_order=101,
        finished_lot_number="FG-LOT-001",
        finished_item_id="FG001",
        quantity_good=95,
        unit="KG"
    )

    assert result.lot_number == "FG-LOT-001"
    assert result.quantity == Decimal("95.000")
    assert result.status == "available"

    assert order.qty_good == Decimal("95.00")
    assert order.finished_at is not None

    link = db.execute(
        select(GenealogyLink).where(
            GenealogyLink.link_type == "produce"
        )
    ).scalar_one()

    assert link.po_id == 101
    assert link.child_lot_id == result.lot_id
    assert link.qty == Decimal("95.000")


def test_invalid_production_quantity(session):
    db, order = session

    with pytest.raises(ValueError):
        complete_production(
            db,
            production_order=101,
            finished_lot_number="FG-LOT-002",
            finished_item_id="FG001",
            quantity_good=-10,
            unit="KG"
        )


def test_quantity_exceeds_planned(session):
    db, order = session

    with pytest.raises(ValueError):
        complete_production(
            db,
            production_order=101,
            finished_lot_number="FG-LOT-003",
            finished_item_id="FG001",
            quantity_good=150,
            unit="KG"
        )


def test_cannot_complete_order_twice(session):
    db, order = session

    complete_production(
        db,
        production_order=101,
        finished_lot_number="FG-LOT-004",
        finished_item_id="FG001",
        quantity_good=90,
        unit="KG"
    )

    with pytest.raises(ValueError):
        complete_production(
            db,
            production_order=101,
            finished_lot_number="FG-LOT-005",
            finished_item_id="FG001",
            quantity_good=85,
            unit="KG"
        )
