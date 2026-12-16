
import pytest

from app import create_app
from extensions import db
from models.serial import Serial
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
    return client.post("/api/production/orders", json={
        "po_id": "PO-001",
        "item_id": "PRODUCT-001",
        "qty_planned": 100
    })


def test_generate_serials(client):
    create_order(client)

    response = client.post("/api/serials/generate", json={
        "po_id": "PO-001",
        "product_code": "ABCD",
        "production_date": "20261216",
        "quantity": 3
    })

    assert response.status_code == 201
    assert len(response.json["serials"]) == 3
    assert response.json["serials"][0]["serial_no"] == (
        "ABCD-20261216-000001-1"
    )


def test_register_serial_manually(client):
    create_order(client)

    response = client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    })

    assert response.status_code == 201
    assert response.json["serial"]["po_id"] == "PO-001"


def test_invalid_check_digit(client):
    create_order(client)

    response = client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-9"
    })

    assert response.status_code == 400
    assert "check digit" in response.json["error"].lower()


def test_invalid_serial_format(client):
    create_order(client)

    response = client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "INVALID-SERIAL"
    })

    assert response.status_code == 400


def test_duplicate_manual_registration(client):
    create_order(client)

    serial_data = {
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    }

    first = client.post(
        "/api/serials/register", json=serial_data
    )

    second = client.post(
        "/api/serials/register", json=serial_data
    )

    assert first.status_code == 201
    assert second.status_code == 400


def test_get_all_serials(client):
    create_order(client)

    client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    })

    response = client.get("/api/serials")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_get_serial_by_number(client):
    create_order(client)

    client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    })

    response = client.get(
        "/api/serials/ABCD-20261216-000001-1"
    )

    assert response.status_code == 200
    assert response.json["serial_no"] == (
        "ABCD-20261216-000001-1"
    )


def test_search_serial(client):
    create_order(client)

    client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    })

    response = client.get("/api/serials/search?q=ABCD")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_generate_serials_for_invalid_order(client):
    response = client.post("/api/serials/generate", json={
        "po_id": "PO-999",
        "product_code": "ABCD",
        "production_date": "20261216",
        "quantity": 2
    })

    assert response.status_code == 400


def test_serial_creation_adds_genealogy(client):
    create_order(client)

    response = client.post("/api/serials/register", json={
        "po_id": "PO-001",
        "serial_no": "ABCD-20261216-000001-1"
    })

    assert response.status_code == 201

    link = GenealogyLink.query.filter_by(
        link_type="pack",
        serial_no="ABCD-20261216-000001-1"
    ).first()

    assert link is not None
    assert link.po_id == "PO-001"
