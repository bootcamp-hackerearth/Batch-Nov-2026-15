
import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from database import Base
from lots.lot import Lot
from lots.split import split_lot
from trace.geneaology import GenealogyLink

# Register referenced tables
from production.orders import ProductionOrder
from serials.serial import Serial


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(bind=engine)

    with TestingSession() as db:
        lot = Lot(
            lot_id=uuid4(),
            item_id="ITEM001",
            lot_number="LOT001",
            quantity=Decimal("100.000"),
            unit="KG",
            status="available",
            received_at=datetime.now(timezone.utc)
        )

        db.add(lot)
        db.commit()

        yield db, lot

    engine.dispose()


def test_successful_split(session):
    db, lot = session

    children = split_lot(
        db,
        lot.lot_id,
        [60, 40]
    )

    assert len(children) == 2
    assert children[0].quantity == Decimal("60")
    assert children[1].quantity == Decimal("40")

    assert lot.quantity == Decimal("0.000")
    assert lot.status == "consumed"

    links = db.scalars(
        select(GenealogyLink).where(
            GenealogyLink.link_type == "split"
        )
    ).all()

    assert len(links) == 2


def test_invalid_split_quantity(session):
    db, lot = session

    with pytest.raises(ValueError):
        split_lot(
            db,
            lot.lot_id,
            [60, 50]
        )

    assert lot.quantity == Decimal("100.000")


def test_split_held_lot(session):
    db, lot = session

    lot.status = "hold"
    db.commit()

    with pytest.raises(PermissionError):
        split_lot(
            db,
            lot.lot_id,
            [60, 40]
        )


def test_split_nonexistent_lot(session):
    db, lot = session

    with pytest.raises(LookupError):
        split_lot(
            db,
            uuid4(),
            [60, 40]
        )


def test_split_with_zero_quantity(session):
    db, lot = session

    with pytest.raises(ValueError):
        split_lot(
            db,
            lot.lot_id,
            [100, 0]
        )


def test_split_with_negative_quantity(session):
    db, lot = session

    with pytest.raises(ValueError):
        split_lot(
            db,
            lot.lot_id,
            [110, -10]
        )
