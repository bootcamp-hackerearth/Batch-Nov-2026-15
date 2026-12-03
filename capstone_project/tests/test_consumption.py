
import pytest

from decimal import Decimal
from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
from lots.lot import Lot
from production.orders import ProductionOrder
from production.consume import consume_lot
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


        lot = Lot(
            lot_id=uuid4(),
            item_id="ITEM001",
            lot_number="LOT001",
            quantity=Decimal("100.000"),
            unit="KG",
            status="available",
            received_at=datetime.now(timezone.utc)
        )

        db.add_all([order, lot])
        db.commit()

        yield db, lot, order

    engine.dispose()


def test_successful_consumption(session):
    db, lot, order = session

    result = consume_lot(
        db,
        production_order=101,
        operation_seq=10,
        lot_id=lot.lot_id,
        qty_used=30
    )

    assert lot.quantity == Decimal("70.000")
    assert result.link_type == "consume"
    assert result.operation_seq == 10
    assert result.qty == Decimal("30")


def test_full_consumption(session):
    db, lot, order = session

    consume_lot(
        db,
        production_order=101,
        operation_seq=20,
        lot_id=lot.lot_id,
        qty_used=100
    )

    assert lot.quantity == Decimal("0.000")
    assert lot.status == "consumed"


def test_excess_consumption(session):
    db, lot, order = session

    with pytest.raises(ValueError):
        consume_lot(
            db,
            production_order=101,
            operation_seq=10,
            lot_id=lot.lot_id,
            qty_used=150
        )


def test_invalid_quantity(session):
    db, lot, order = session

    with pytest.raises(ValueError):
        consume_lot(
            db,
            production_order=101,
            operation_seq=10,
            lot_id=lot.lot_id,
            qty_used=-10
        )


def test_consumption_from_held_lot(session):
    db, lot, order = session

    lot.status = "hold"
    db.commit()

    with pytest.raises(PermissionError):
        consume_lot(
            db,
            production_order=101,
            operation_seq=10,
            lot_id=lot.lot_id,
            qty_used=10
        )
