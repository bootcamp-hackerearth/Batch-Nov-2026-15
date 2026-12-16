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

    dup = client.post("/api/v1/lots", json=payload)
    assert dup.status_code == 409

    bad_qty = client.post("/api/v1/lots", json={**payload, "lot_number": "LOT-API-002", "quantity": -5})
    assert bad_qty.status_code == 422

    assert client.get("/api/v1/lots").get_json()["count"] == 1
    assert client.get(f"/api/v1/lots/{lot_id}").status_code == 200
    assert client.get("/api/v1/lots/9999").status_code == 404

    patch_res = client.patch(f"/api/v1/lots/{lot_id}", json={"status": "hold"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["status"] == "hold"


def test_production_orders_crud(client):
    res = client.post("/api/v1/production-orders", json={"item_id": 201, "qty_planned": 50})
    assert res.status_code == 201
    po_id = res.get_json()["po_id"]
    assert res.get_json()["finished_at"] is None

    bad_po = client.post("/api/v1/production-orders", json={"item_id": 201, "qty_planned": 0})
    assert bad_po.status_code == 422

    patch_res = client.patch(
        f"/api/v1/production-orders/{po_id}",
        json={"qty_good": 48, "mark_finished": True},
    )
    assert patch_res.status_code == 200
    data = patch_res.get_json()
    assert data["qty_good"] == 48.0
    assert data["finished_at"] is not None

    assert client.get("/api/v1/production-orders").get_json()["count"] == 1
    assert client.get("/api/v1/production-orders/9999").status_code == 404


def test_holds_place_and_release(client):
    lot_res = client.post("/api/v1/lots", json={
        "item_id": 101,
        "lot_number": "LOT-HOLD-001",
        "quantity": 50,
        "unit": "kg",
        "supplier_id": 10,
    })
    lot_id = lot_res.get_json()["lot_id"]

    hold_res = client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "QA check"})
    assert hold_res.status_code == 201
    hold_id = hold_res.get_json()["hold_id"]
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "hold"

    rel_res = client.patch(f"/api/v1/holds/{hold_id}/release", json={"released_by": "qa_lead"})
    assert rel_res.status_code == 200
    assert rel_res.get_json()["released_at"] is not None
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "released"


def test_shipments_create_and_block_held_lot(client):
    lot_res = client.post("/api/v1/lots", json={
        "item_id": 101,
        "lot_number": "LOT-SHIP-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": 10,
    })
    lot_id = lot_res.get_json()["lot_id"]

    ship_res = client.post("/api/v1/shipments", json={
        "customer_id": 1001,
        "lines": [{"lot_id": lot_id, "qty": 25}],
    })
    assert ship_res.status_code == 201
    assert len(ship_res.get_json()["lines"]) == 1
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["quantity"] == 75.0

    client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "Damage"})
    blocked = client.post("/api/v1/shipments", json={
        "customer_id": 1001,
        "lines": [{"lot_id": lot_id, "qty": 10}],
    })
    assert blocked.status_code == 409