
import pytest

from app import create_app
from extensions import db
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


def create_order(client, po_id="PO-001"):
    return client.post("/api/production/orders", json={
        "po_id": po_id,
        "item_id": "PRODUCT-001",
        "qty_planned": 100
    })


def create_lot(client):
    response = client.post("/api/lots", json={
        "item_id": "RAW-001",
        "lot_number": "RAW-LOT-001",
        "quantity": 50,
        "unit": "kg",
        "supplier_id": "SUP-001"
    })

    assert response.status_code == 201
    return response.json["lot"]["lot_id"]


def test_create_production_order(client):
    response = create_order(client)

    assert response.status_code == 201
    assert response.json["order"]["po_id"] == "PO-001"
    assert response.json["order"]["qty_planned"] == "100.000"
    assert response.json["order"]["qty_good"] == "0.000"


def test_get_all_production_orders(client):
    create_order(client)

    response = client.get("/api/production/orders")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_get_production_order_by_id(client):
    create_order(client)

    response = client.get("/api/production/orders/PO-001")

    assert response.status_code == 200
    assert response.json["item_id"] == "PRODUCT-001"


def test_production_order_not_found(client):
    response = client.get("/api/production/orders/PO-999")

    assert response.status_code == 404


def test_invalid_planned_quantity(client):
    response = client.post("/api/production/orders", json={
        "po_id": "PO-002",
        "item_id": "PRODUCT-001",
        "qty_planned": -10
    })

    assert response.status_code == 400


def test_duplicate_production_order(client):
    first = create_order(client)
    second = create_order(client)

    assert first.status_code == 201
    assert second.status_code == 400


def test_record_material_consumption(client):
    create_order(client)
    lot_id = create_lot(client)

    response = client.post(
        "/api/production/orders/PO-001/consumptions",
        json={
            "lot_id": lot_id,
            "quantity": 20,
            "operation_seq": 1
        }
    )

    assert response.status_code == 201
    assert response.json["consumption"]["link_type"] == "consume"
    assert response.json["consumption"]["quantity"] == "20.000"


def test_view_consumptions(client):
    create_order(client)
    lot_id = create_lot(client)

    client.post(
        "/api/production/orders/PO-001/consumptions",
        json={
            "lot_id": lot_id,
            "quantity": 20,
            "operation_seq": 1
        }
    )

    response = client.get(
        "/api/production/orders/PO-001/consumptions"
    )

    assert response.status_code == 200
    assert len(response.json) == 1


def test_consumption_exceeds_lot_quantity(client):
    create_order(client)
    lot_id = create_lot(client)

    response = client.post(
        "/api/production/orders/PO-001/consumptions",
        json={
            "lot_id": lot_id,
            "quantity": 100,
            "operation_seq": 1
        }
    )

    assert response.status_code == 400


def test_consumption_creates_genealogy_link(client):
    create_order(client)
    lot_id = create_lot(client)

    client.post(
        "/api/production/orders/PO-001/consumptions",
        json={
            "lot_id": lot_id,
            "quantity": 10,
            "operation_seq": 2
        }
    )

    link = GenealogyLink.query.filter_by(
        po_id="PO-001",
        link_type="consume"
    ).first()

    assert link is not None
    assert link.parent_lot_id == lot_id
    assert link.operation_seq == 2
