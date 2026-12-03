import pytest
import uuid

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from database import Base
from lots.lot import Lot
from lots.merge import merge_lots
from trace.geneaology import GenealogyLink

# Import these so their tables are registered with SQLAlchemy
from production.orders import ProductionOrder
from serials.serial import Serial


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(bind=engine)
    db_session = TestingSession()

    yield db_session

    db_session.close()
    engine.dispose()


@pytest.fixture
def two_lots(session):
    lot1 = Lot(
        item_id="ITEM-001",
        lot_number="LOT-001",
        quantity=Decimal("50.000"),
        unit="kg",
        received_at=datetime.now(timezone.utc),
        status="available"
    )

    lot2 = Lot(
        item_id="ITEM-001",
        lot_number="LOT-002",
        quantity=Decimal("30.000"),
        unit="kg",
        received_at=datetime.now(timezone.utc),
        status="available"
    )

    session.add_all([lot1, lot2])
    session.commit()

    return lot1, lot2


def test_successful_merge(session, two_lots):
    lot1, lot2 = two_lots

    merged = merge_lots(
        session,
        [lot1.lot_id, lot2.lot_id],
        "MERGED-001"
    )

    session.commit()

    assert merged.lot_number == "MERGED-001"
    assert merged.quantity == Decimal("80.000")
    assert merged.item_id == "ITEM-001"
    assert merged.unit == "kg"
    assert merged.status == "available"

    assert lot1.quantity == Decimal("0")
    assert lot1.status == "consumed"

    assert lot2.quantity == Decimal("0")
    assert lot2.status == "consumed"

    links = session.scalars(
        select(GenealogyLink).where(
            GenealogyLink.link_type == "merge"
        )
    ).all()

    assert len(links) == 2


def test_merge_requires_at_least_two_lots(session):
    with pytest.raises(ValueError, match="At least two"):
        merge_lots(session, [])


def test_merge_rejects_duplicate_lot_ids(session, two_lots):
    lot1, _ = two_lots

    with pytest.raises(ValueError, match="Duplicate"):
        merge_lots(session, [lot1.lot_id, lot1.lot_id])


def test_merge_rejects_missing_lot(session, two_lots):
    lot1, _ = two_lots
    missing_id = uuid.uuid4()

    with pytest.raises(ValueError, match="could not be found"):
        merge_lots(session, [lot1.lot_id, missing_id])


def test_merge_rejects_held_lot(session, two_lots):
    lot1, lot2 = two_lots
    lot1.status = "hold"
    session.commit()

    with pytest.raises(ValueError, match="not available"):
        merge_lots(session, [lot1.lot_id, lot2.lot_id])


def test_merge_rejects_different_items(session, two_lots):
    lot1, lot2 = two_lots
    lot2.item_id = "ITEM-002"
    session.commit()

    with pytest.raises(ValueError, match="same item"):
        merge_lots(session, [lot1.lot_id, lot2.lot_id])


def test_merge_rejects_different_units(session, two_lots):
    lot1, lot2 = two_lots
    lot2.unit = "litres"
    session.commit()

    with pytest.raises(ValueError, match="same unit"):
        merge_lots(session, [lot1.lot_id, lot2.lot_id])


def test_merge_rejects_zero_quantity(session, two_lots):
    lot1, lot2 = two_lots
    lot1.quantity = Decimal("0")
    session.commit()

    with pytest.raises(ValueError, match="no quantity"):
        merge_lots(session, [lot1.lot_id, lot2.lot_id])