
import pytest
from datetime import datetime
from decimal import Decimal

from app import create_app
from extensions import db
from models.serial import Serial
from models.lot import Lot
from models.shipment import Shipment
from models.shipment_line import ShipmentLine
from models.genealogy_link import GenealogyLink


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False
    })

    with app.app_context():
        db.create_all()

        with app.test_client() as test_client:
            yield test_client

        db.session.remove()
        db.drop_all()


def create_order(client):
    response = client.post("/api/production/orders", json={
        "po_id": "PO-001",
        "item_id": "PRODUCT-001",
        "qty_planned": 100
    })

    assert response.status_code == 201


def create_serial(client, serial_no="TEST-001"):
    create_order(client)

    serial = Serial(
        serial_no=serial_no,
        item_id="PRODUCT-001",
        po_id="PO-001",
        produced_at=datetime(2026, 12, 16),
        status="produced",
        shipped=False
    )

    db.session.add(serial)
    db.session.commit()

    return serial_no


def create_lot(client, quantity=50):
    response = client.post("/api/lots", json={
        "item_id": "RAW-001",
        "lot_number": "RAW-LOT-001",
        "quantity": quantity,
        "unit": "kg",
        "supplier_id": "SUP-001"
    })

    assert response.status_code == 201

    return response.json["lot"]["lot_id"]


def test_create_serial_shipment(client):
    serial_no = create_serial(client)

    response = client.post("/api/shipments/serial", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "serial_numbers": [serial_no]
    })

    assert response.status_code == 201
    assert response.json["shipment"]["customer_id"] == "CUST-001"
    assert len(response.json["shipment"]["lines"]) == 1


def test_serial_status_updated_after_shipment(client):
    serial_no = create_serial(client)

    client.post("/api/shipments/serial", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "serial_numbers": [serial_no]
    })

    serial = db.session.get(Serial, serial_no)

    assert serial.status == "shipped"
    assert serial.shipped is True


def test_duplicate_serial_shipment_rejected(client):
    serial_no = create_serial(client)

    first = client.post("/api/shipments/serial", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "serial_numbers": [serial_no]
    })

    second = client.post("/api/shipments/serial", json={
        "customer_id": "CUST-002",
        "ship_date": "2026-12-16",
        "serial_numbers": [serial_no]
    })

    assert first.status_code == 201
    assert second.status_code == 400


def test_serial_shipment_creates_genealogy_link(client):
    serial_no = create_serial(client)

    client.post("/api/shipments/serial", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "serial_numbers": [serial_no]
    })

    link = GenealogyLink.query.filter_by(
        serial_no=serial_no,
        link_type="ship"
    ).first()

    assert link is not None


def test_create_bulk_lot_shipment(client):
    lot_id = create_lot(client)

    response = client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    assert response.status_code == 201
    assert response.json["shipment"]["customer_id"] == "CUST-001"
    assert response.json["shipment"]["lines"][0]["qty"] == 10.0


def test_bulk_shipment_reduces_lot_quantity(client):
    lot_id = create_lot(client)

    client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    lot = db.session.get(Lot, lot_id)

    assert lot.quantity == Decimal("40.000")


def test_bulk_shipment_exceeds_available_quantity(client):
    lot_id = create_lot(client)

    response = client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 100
    })

    assert response.status_code == 400


def test_held_lot_cannot_be_shipped(client):
    lot_id = create_lot(client)

    lot = db.session.get(Lot, lot_id)
    lot.status = "hold"
    db.session.commit()

    response = client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    assert response.status_code == 400


def test_bulk_shipment_creates_genealogy_link(client):
    lot_id = create_lot(client)

    client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    link = GenealogyLink.query.filter_by(
        parent_lot_id=lot_id,
        link_type="ship"
    ).first()

    assert link is not None
    assert link.qty == Decimal("10.000")


def test_view_shipments(client):
    lot_id = create_lot(client)

    client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    response = client.get("/api/shipments")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_get_shipment_by_id(client):
    lot_id = create_lot(client)

    created = client.post("/api/shipments/bulk-lot", json={
        "customer_id": "CUST-001",
        "ship_date": "2026-12-16",
        "lot_id": lot_id,
        "quantity": 10
    })

    ship_id = created.json["shipment"]["ship_id"]

    response = client.get("/api/shipments/" + ship_id)

    assert response.status_code == 200
    assert response.json["customer_id"] == "CUST-001"


def test_shipment_not_found(client):
    response = client.get("/api/shipments/SHIP-INVALID")

    assert response.status_code == 404
