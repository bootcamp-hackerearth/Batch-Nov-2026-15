import pytest

from api import create_app
from config import TestingConfig
from db.models import db
from traceability.ids import is_valid_uuid
from traceability.serials.check_digit import calculate_check_digit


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
        "item_id": "ITEM-101",
        "lot_number": "LOT-API-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": "SUP-10",
        "supplier_lot_no": "SUP-A1",
    }
    res = client.post("/api/v1/lots", json=payload)
    assert res.status_code == 201
    lot_id = res.get_json()["lot_id"]
    assert is_valid_uuid(lot_id)

    dup = client.post("/api/v1/lots", json=payload)
    assert dup.status_code == 409

    # Nullable supplier_id allowed; duplicate with NULL supplier_id blocked (R-03)
    null_sup_payload = {
        "item_id": "ITEM-101",
        "lot_number": "LOT-API-NULL",
        "quantity": 25,
        "unit": "kg",
    }
    assert client.post("/api/v1/lots", json=null_sup_payload).status_code == 201
    assert client.post("/api/v1/lots", json=null_sup_payload).status_code == 409

    bad_qty = client.post(
        "/api/v1/lots",
        json={**payload, "lot_number": "LOT-API-002", "quantity": -5},
    )
    assert bad_qty.status_code == 422

    assert client.get("/api/v1/lots").get_json()["count"] == 2
    assert client.get(f"/api/v1/lots/{lot_id}").status_code == 200
    assert client.get("/api/v1/lots/9999").status_code == 400
    assert client.get("/api/v1/lots/00000000-0000-4000-8000-000000009999").status_code == 404

    patch_res = client.patch(f"/api/v1/lots/{lot_id}", json={"status": "hold"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["status"] == "hold"


def test_production_orders_crud(client):
    res = client.post(
        "/api/v1/production-orders",
        json={"po_id": "PO-API-001", "item_id": "ITEM-201", "qty_planned": 50},
    )
    assert res.status_code == 201
    po_id = res.get_json()["po_id"]
    assert po_id == "PO-API-001"
    assert res.get_json()["finished_at"] is None

    dup = client.post(
        "/api/v1/production-orders",
        json={"po_id": "PO-API-001", "item_id": "ITEM-201", "qty_planned": 50},
    )
    assert dup.status_code == 409

    bad_po = client.post(
        "/api/v1/production-orders",
        json={"item_id": "ITEM-201", "qty_planned": 0},
    )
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
    assert client.get("/api/v1/production-orders/PO-DOES-NOT-EXIST").status_code == 404


def test_consume_edge_cases(client):
    assert client.post(
        "/api/v1/production-orders/PO-MISSING/consume",
        json={"lot_id": "11111111-0000-4000-8000-000000000001", "qty": 1},
    ).status_code == 404

    po_res = client.post(
        "/api/v1/production-orders",
        json={"po_id": "PO-EDGE-001", "item_id": "ITEM-201", "qty_planned": 20},
    )
    assert po_res.status_code == 201
    po_id = po_res.get_json()["po_id"]

    lot_res = client.post("/api/v1/lots", json={
        "item_id": "ITEM-101",
        "lot_number": "LOT-EDGE-001",
        "quantity": 10,
        "unit": "kg",
        "supplier_id": "SUP-10",
    })
    assert lot_res.status_code == 201
    lot_id = lot_res.get_json()["lot_id"]

    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": "123", "qty": 1},
    ).status_code == 400
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": 10.5, "qty": 1},
    ).status_code == 422
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": True, "qty": 1},
    ).status_code == 422
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "qty": 15},
    ).status_code == 422

    partial_res = client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": None, "qty": 4},
    )
    assert partial_res.status_code == 201
    assert is_valid_uuid(partial_res.get_json()["link_id"])
    lot_after_partial = client.get(f"/api/v1/lots/{lot_id}").get_json()
    assert lot_after_partial["quantity"] == 6.0
    assert lot_after_partial["status"] == "available"

    final_res = client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": 20, "qty": 6},
    )
    assert final_res.status_code == 201
    lot_after_final = client.get(f"/api/v1/lots/{lot_id}").get_json()
    assert lot_after_final["quantity"] == 0.0
    assert lot_after_final["status"] == "consumed"

    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "qty": 1},
    ).status_code == 409


def test_holds_place_and_release(client):
    lot_res = client.post("/api/v1/lots", json={
        "item_id": "ITEM-101",
        "lot_number": "LOT-HOLD-001",
        "quantity": 50,
        "unit": "kg",
        "supplier_id": "SUP-10",
    })
    lot_id = lot_res.get_json()["lot_id"]

    hold_res = client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "QA check"})
    assert hold_res.status_code == 201
    hold_id = hold_res.get_json()["hold_id"]
    assert is_valid_uuid(hold_id)
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "hold"

    rel_res = client.patch(f"/api/v1/holds/{hold_id}/release", json={"released_by": "qa_lead"})
    assert rel_res.status_code == 200
    assert rel_res.get_json()["released_at"] is not None
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "released"

    assert client.post("/api/v1/holds", json={"lot_id": "123", "reason": "Bad ID"}).status_code == 400


def test_shipments_create_and_block_held_lot(client):
    lot_res = client.post("/api/v1/lots", json={
        "item_id": "ITEM-101",
        "lot_number": "LOT-SHIP-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": "SUP-10",
    })
    lot_id = lot_res.get_json()["lot_id"]

    ship_res = client.post("/api/v1/shipments", json={
        "ship_id": "SHIP-API-001",
        "customer_id": "CUST-1001",
        "ship_date": "2026-12-24",
        "lines": [{"lot_id": lot_id, "qty": 25}],
    })
    assert ship_res.status_code == 201
    assert ship_res.get_json()["ship_id"] == "SHIP-API-001"
    assert ship_res.get_json()["ship_date"] == "2026-12-24"
    assert len(ship_res.get_json()["lines"]) == 1
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["quantity"] == 75.0

    # Partial deduction rolls back when a later line fails validation
    bad_ship = client.post("/api/v1/shipments", json={
        "ship_id": "SHIP-API-BAD",
        "customer_id": "CUST-1001",
        "lines": [
            {"lot_id": lot_id, "qty": 10},
            {"lot_id": "not-a-uuid", "qty": 5},
        ],
    })
    assert bad_ship.status_code == 400
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["quantity"] == 75.0

    client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "Damage"})
    blocked = client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1001",
        "lines": [{"lot_id": lot_id, "qty": 10}],
    })
    assert blocked.status_code == 409


def test_tdd_split_consume_serial_trace_and_recall(client):
    lot_res = client.post("/api/v1/lots", json={
        "item_id": "ITEM-101",
        "lot_number": "LOT-TDD-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": "SUP-10",
    })
    parent_id = lot_res.get_json()["lot_id"]
    assert is_valid_uuid(parent_id)

    bad_split = client.post(
        f"/api/v1/lots/{parent_id}/split",
        json={"parts": [{"quantity": 60}, {"quantity": 50}]},
    )
    assert bad_split.status_code == 422

    split_res = client.post(
        f"/api/v1/lots/{parent_id}/split",
        json={"parts": [{"quantity": 60}, {"quantity": 40}]},
    )
    assert split_res.status_code == 201
    child1_id, child2_id = split_res.get_json()["child_lot_ids"]
    assert is_valid_uuid(child1_id) and is_valid_uuid(child2_id)

    # Auto-generated PO ID when omitted
    po_res = client.post(
        "/api/v1/production-orders",
        json={"item_id": "ITEM-201", "qty_planned": 10},
    )
    po_id = po_res.get_json()["po_id"]
    assert po_id.startswith("PO-")

    # Hold & release child1
    assert client.post(f"/api/v1/lots/{child1_id}/hold", json={"reason": "QA"}).status_code == 200
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": child1_id, "operation_seq": 10, "qty": 20},
    ).status_code == 409
    assert client.post(f"/api/v1/lots/{child1_id}/release", json={}).status_code == 422
    assert client.post(
        f"/api/v1/lots/{child1_id}/release",
        json={"quality_approval_ref": "QA-OK-1"},
    ).status_code == 200

    # Consume child1, register serial, and ship
    cons_res = client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": child1_id, "operation_seq": 10, "qty": 20},
    )
    assert cons_res.status_code == 201
    assert is_valid_uuid(cons_res.get_json()["link_id"])

    assert client.post(
        "/api/v1/serials",
        json={"serial_no": "ITEM01-20261216-000001-9", "item_id": "ITEM-201", "po_id": po_id},
    ).status_code == 422
    prefix = "ITEM01-20261216-000001"
    valid_serial = f"{prefix}-{calculate_check_digit(prefix)}"
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": po_id},
    ).status_code == 201

    ship_res = client.post("/api/v1/shipments", json={
        "ship_id": "SHIP-TDD-001",
        "customer_id": "CUST-5001",
        "lines": [{"serial_no": valid_serial, "qty": 1}],
    })
    assert ship_res.status_code == 201

    # Backward, Forward, and Recall Scope
    back = client.get(f"/api/v1/trace/backward?serial={valid_serial}").get_json()
    assert parent_id in back["lots"] and child1_id in back["lots"]
    assert po_id in back["production_orders"]

    assert client.get("/api/v1/trace/forward?lot=1").status_code == 400
    fwd = client.get(f"/api/v1/trace/forward?lot={parent_id}").get_json()
    assert valid_serial in fwd["serials"]
    assert "SHIP-TDD-001" in fwd["shipments"]
    assert "CUST-5001" in fwd["customers"]

    recall = client.get("/api/v1/recall-scope?lot_number=LOT-TDD-001").get_json()
    assert valid_serial in recall["serials"]
    assert recall["in_stock_qty"] == 40.0

def test_serials_list_and_edge_cases(client):
    assert client.post("/api/v1/serials", json={"serial_no": "X"}).status_code == 422

    # Invalid calendar date (Feb 30) blocked by R-08 even if check digit matches
    prefix_bad_date = "PROD-20260230-000001"
    bad_date_serial = f"{prefix_bad_date}-{calculate_check_digit(prefix_bad_date)}"
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": bad_date_serial, "item_id": "ITEM-201", "po_id": "PO-MISSING"},
    ).status_code == 422

    # Missing PO returns 404 for an otherwise valid serial
    prefix = "PROD-20261230-000099"
    valid_serial = f"{prefix}-{calculate_check_digit(prefix)}"
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-MISSING"},
    ).status_code == 404

    client.post("/api/v1/production-orders", json={"po_id": "PO-SER-01", "item_id": "ITEM-201", "qty_planned": 5})
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-SER-01"},
    ).status_code == 201
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-SER-01"},
    ).status_code == 409

    listing = client.get("/api/v1/serials")
    assert listing.status_code == 200
    assert listing.get_json()["count"] == 1