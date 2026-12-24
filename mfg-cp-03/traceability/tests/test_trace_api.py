
from datetime import date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import traceability.api.recall as recall_api
from traceability.api import create_app
import traceability.api.trace as trace_api
from traceability.database.base import Base
from traceability.database.models import (
    Lot,
    ProductionOrder,
    Serial,
    GenealogyLink,
    Shipment,
    ShipmentLine,
)


@pytest.fixture
def api_client(monkeypatch):
    # Create an isolated in-memory SQLite database.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    TestSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    # Replace the API's MySQL session factory.
    monkeypatch.setattr(
        trace_api,
        "SessionLocal",
        TestSessionLocal,
    )
    monkeypatch.setattr(
        recall_api,
        "SessionLocal",
        TestSessionLocal,
    )
    app = create_app()
    app.config["TESTING"] = True

    yield app.test_client()

    engine.dispose()


@pytest.fixture
def trace_data(api_client):
    with trace_api.SessionLocal() as session:
        # Create raw-material and split lots.
        raw_lot = Lot(
            lot_id="RAW-LOT-001",
            item_id="STEEL",
            lot_number="RAW-001",
            quantity=Decimal("100.000"),
            unit="kg",
            status="available",
            supplier_id="SUPPLIER-1",
            supplier_lot_no="SUP-001",
            received_at=datetime(2026, 12, 1),
        )

        parent_lot = Lot(
            lot_id="PARENT-LOT-001",
            item_id="STEEL",
            lot_number="PARENT-001",
            quantity=Decimal("0.000"),
            unit="kg",
            status="consumed",
            received_at=datetime(2026, 12, 2),
        )

        child_lot = Lot(
            lot_id="CHILD-LOT-001",
            item_id="STEEL",
            lot_number="CHILD-001",
            quantity=Decimal("50.000"),
            unit="kg",
            status="available",
            received_at=datetime(2026, 12, 2),
        )

        po = ProductionOrder(
            po_id="PO-TEST-001",
            item_id="FG01",
            qty_planned=Decimal("10.000"),
            qty_good=Decimal("1.000"),
            started_at=datetime(2026, 12, 3),
            finished_at=datetime(2026, 12, 3),
        )

        serial = Serial(
            serial_no="FG01-20261203-000001-0",
            item_id="FG01",
            po_id="PO-TEST-001",
            produced_at=datetime(2026, 12, 3),
            status="shipped",
        )

        shipment = Shipment(
            ship_id="SHIP-TEST-001",
            customer_id="CUSTOMER-TEST-001",
            ship_date=date(2026, 12, 4),
        )

        session.add_all([
            raw_lot,
            parent_lot,
            child_lot,
            po,
        ])
        session.flush()

        session.add_all([
            serial,
            shipment,
        ])
        session.flush()

        session.add_all([
            GenealogyLink(
                link_id="LINK-CONSUME-001",
                link_type="consume",
                parent_lot_id=raw_lot.lot_id,
                po_id=po.po_id,
                qty=Decimal("10.000"),
                created_at=datetime(2026, 12, 3),
            ),
            GenealogyLink(
                link_id="LINK-PACK-001",
                link_type="pack",
                po_id=po.po_id,
                serial_no=serial.serial_no,
                qty=Decimal("1.000"),
                created_at=datetime(2026, 12, 3),
            ),
            GenealogyLink(
                link_id="LINK-SPLIT-001",
                link_type="split",
                parent_lot_id=parent_lot.lot_id,
                child_lot_id=child_lot.lot_id,
                qty=Decimal("50.000"),
                created_at=datetime(2026, 12, 2),
            ),
        ])

        session.add(
            ShipmentLine(
                shipment_line_id="SHIP-LINE-001",
                ship_id=shipment.ship_id,
                serial_no=serial.serial_no,
                qty=Decimal("1.000"),
            )
        )

        session.commit()

    return api_client


def test_backward_trace_by_serial(trace_data):
    response = trace_data.get(
        "/api/v1/trace/backward?serial=FG01-20261203-000001-0"
    )

    assert response.status_code == 200

    result = response.get_json()

    assert "RAW-LOT-001" in result["lots"]
    assert "PO-TEST-001" in result["production_orders"]
    assert result["depth"] == 1


def test_backward_trace_through_split(trace_data):
    response = trace_data.get(
        "/api/v1/trace/backward?lot=CHILD-LOT-001"
    )

    assert response.status_code == 200

    result = response.get_json()

    assert "CHILD-LOT-001" in result["lots"]
    assert "PARENT-LOT-001" in result["lots"]
    assert result["depth"] == 1


def test_forward_trace_by_lot(trace_data):
    response = trace_data.get(
        "/api/v1/trace/forward?lot=RAW-LOT-001"
    )

    assert response.status_code == 200

    result = response.get_json()

    assert "PO-TEST-001" in result["production_orders"]
    assert "FG01-20261203-000001-0" in result["serials"]
    assert "SHIP-TEST-001" in result["shipments"]
    assert "CUSTOMER-TEST-001" in result["customers"]


def test_forward_trace_missing_lot(trace_data):
    response = trace_data.get("/api/v1/trace/forward")

    assert response.status_code == 422
    assert response.get_json()["message"] == "lot is required"


def test_backward_trace_missing_parameters(trace_data):
    response = trace_data.get("/api/v1/trace/backward")

    assert response.status_code == 422
    assert response.get_json()["message"] == (
        "provide exactly one of serial or lot"
    )


def test_backward_trace_both_parameters(trace_data):
    response = trace_data.get(
        "/api/v1/trace/backward?serial=ABC&lot=XYZ"
    )

    assert response.status_code == 422


def test_forward_trace_unknown_lot(trace_data):
    response = trace_data.get(
        "/api/v1/trace/forward?lot=UNKNOWN-LOT"
    )

    assert response.status_code == 404
    assert response.get_json()["message"] == "lot not found"


def test_backward_trace_unknown_serial(trace_data):
    response = trace_data.get(
        "/api/v1/trace/backward?serial=UNKNOWN-SERIAL"
    )

    assert response.status_code == 404
    assert response.get_json()["message"] == "serial not found"
def test_backward_trace_by_finished_lot(trace_data):
    # Create a finished-goods lot linked to the production order.
    with trace_api.SessionLocal() as session:
        finished_lot = Lot(
            lot_id="FG-LOT-001",
            item_id="FG01",
            lot_number="FG-001",
            quantity=Decimal("1.000"),
            unit="pcs",
            status="available",
            received_at=datetime(2026, 12, 3),
        )

        session.add(finished_lot)
        session.flush()

        session.add(
            GenealogyLink(
                link_id="LINK-PACK-FG-001",
                link_type="pack",
                child_lot_id="FG-LOT-001",
                po_id="PO-TEST-001",
                qty=Decimal("1.000"),
                created_at=datetime(2026, 12, 3),
            )
        )

        session.commit()

    response = trace_data.get(
        "/api/v1/trace/backward?lot=FG-LOT-001"
    )

    assert response.status_code == 200

    result = response.get_json()

    assert "FG-LOT-001" in result["lots"]
    assert "RAW-LOT-001" in result["lots"]
    assert "PO-TEST-001" in result["production_orders"]
    assert result["depth"] == 1










def test_recall_scope_by_lot_number(trace_data):
    response = trace_data.get(
        "/api/v1/recall-scope?lot_number=RAW-001"
    )

    assert response.status_code == 200

    result = response.get_json()

    assert "FG01-20261203-000001-0" in result["serials"]
    assert "SHIP-TEST-001" in result["shipments"]
    assert "CUSTOMER-TEST-001" in result["customers"]
    assert result["in_stock_qty"] == "100.000"


def test_recall_scope_unknown_lot_number(trace_data):
    response = trace_data.get(
        "/api/v1/recall-scope?lot_number=UNKNOWN"
    )

    assert response.status_code == 404


def test_recall_scope_missing_lot_number(trace_data):
    response = trace_data.get("/api/v1/recall-scope")

    assert response.status_code == 422
