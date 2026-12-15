"""API integration tests for health, lots, and production-orders endpoints."""

import pytest

from api import create_app
from config import TestingConfig
from db.models import db


@pytest.fixture
def client():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_health_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_lots_crud_and_constraints(client):
    # 1. Create a valid lot
    payload = {
        "item_id": 101,
        "lot_number": "LOT-API-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": 10,
        "supplier_lot_no": "SUP-A1",
    }
    res = client.post("/api/v1/lots", json=payload)
    assert res.status_code == 201
    lot_id = res.get_json()["lot_id"]

    # 2. Duplicate lot_number for same item_id + supplier_id -> 409 (R-03)
    dup = client.post("/api/v1/lots", json=payload)
    assert dup.status_code == 409

    # 3. Negative quantity -> 422 (R-01)
    bad_qty = client.post("/api/v1/lots", json={**payload, "lot_number": "LOT-API-002", "quantity": -5})
    assert bad_qty.status_code == 422

    # 4. List & Get
    assert client.get("/api/v1/lots").get_json()["count"] == 1
    assert client.get(f"/api/v1/lots/{lot_id}").status_code == 200
    assert client.get("/api/v1/lots/9999").status_code == 404

    # 5. PATCH status to hold, then consumed
    patch_res = client.patch(f"/api/v1/lots/{lot_id}", json={"status": "hold"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["status"] == "hold"


def test_production_orders_crud(client):
    # 1. Create production order
    res = client.post("/api/v1/production-orders", json={"item_id": 201, "qty_planned": 50})
    assert res.status_code == 201
    po_id = res.get_json()["po_id"]
    assert res.get_json()["finished_at"] is None

    # 2. Invalid qty_planned <= 0 -> 422
    bad_po = client.post("/api/v1/production-orders", json={"item_id": 201, "qty_planned": 0})
    assert bad_po.status_code == 422

    # 3. PATCH qty_good and mark_finished
    patch_res = client.patch(
        f"/api/v1/production-orders/{po_id}",
        json={"qty_good": 48, "mark_finished": True},
    )
    assert patch_res.status_code == 200
    data = patch_res.get_json()
    assert data["qty_good"] == 48.0
    assert data["finished_at"] is not None

    # 4. List & 404 check
    assert client.get("/api/v1/production-orders").get_json()["count"] == 1
    assert client.get("/api/v1/production-orders/9999").status_code == 404