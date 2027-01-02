import pytest

from api import create_app
from config import TestingConfig
from db.models import GenealogyLinkModel, db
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

    # Reject >3 decimal places and bogus status query filter
    bad_scale = client.post(
        "/api/v1/lots",
        json={**payload, "lot_number": "LOT-API-SCALE", "quantity": 10.1234},
    )
    assert bad_scale.status_code == 422
    assert client.get("/api/v1/lots?status=invalid").status_code == 422

    # Nullable supplier_id allowed; duplicate with NULL supplier_id blocked (R-03)
    null_sup_payload = {
        "item_id": "ITEM-101",
        "lot_number": "LOT-API-NULL",
        "quantity": 25,
        "unit": "kg",
    }
    null_lot_id = client.post("/api/v1/lots", json=null_sup_payload).get_json()["lot_id"]
    assert client.post("/api/v1/lots", json=null_sup_payload).status_code == 409

    # Split collision for nullable supplier_id is blocked (R-03)
    assert client.post(
        "/api/v1/lots",
        json={"item_id": "ITEM-101", "lot_number": "LOT-API-NULL-S1", "quantity": 5, "unit": "kg"},
    ).status_code == 201
    assert client.post(
        f"/api/v1/lots/{null_lot_id}/split",
        json={"parts": [{"quantity": 10}, {"quantity": 15}]},
    ).status_code == 409

    # Non-dict JSON body returns 400 (not 500)
    assert client.post(f"/api/v1/lots/{lot_id}/split", json=["not-a-dict"]).status_code == 400
    assert client.post(f"/api/v1/lots/{lot_id}/hold", json=["not-a-dict"]).status_code == 400
    assert client.post(f"/api/v1/lots/{lot_id}/release", json=["not-a-dict"]).status_code == 400

    # Child lot_number exceeding VARCHAR(64) returns 422 (not DB DataError)
    long_lot_id = client.post(
        "/api/v1/lots",
        json={"item_id": "ITEM-101", "lot_number": "L" * 63, "quantity": 10, "unit": "kg", "supplier_id": "SUP-10"},
    ).get_json()["lot_id"]
    assert client.post(
        f"/api/v1/lots/{long_lot_id}/split",
        json={"parts": [{"quantity": 5}, {"quantity": 5}]},
    ).status_code == 422

    bad_qty = client.post(
        "/api/v1/lots",
        json={**payload, "lot_number": "LOT-API-002", "quantity": -5},
    )
    assert bad_qty.status_code == 422

    assert client.get("/api/v1/lots").get_json()["count"] == 4
    assert client.get(f"/api/v1/lots/{lot_id}").status_code == 200
    assert client.get("/api/v1/lots/9999").status_code == 400
    assert client.get("/api/v1/lots/00000000-0000-4000-8000-000000009999").status_code == 404

    patch_res = client.patch(f"/api/v1/lots/{lot_id}", json={"status": "hold"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["status"] == "hold"
    # TDD Sec. 16: hold -> consumed is not allowed
    assert client.patch(f"/api/v1/lots/{lot_id}", json={"status": "consumed"}).status_code == 409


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

    assert client.post(f"/api/v1/production-orders/{po_id}/consume", json=["bad"]).status_code == 400
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": "123", "qty": 1},
    ).status_code == 400
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": 0, "qty": 1},
    ).status_code == 422
    assert client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={"lot_id": lot_id, "operation_seq": -5, "qty": 1},
    ).status_code == 422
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
        json={"lot_id": lot_id, "qty": 1.1234},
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

    assert client.post("/api/v1/holds", json={"lot_id": "   ", "reason": "Blank"}).status_code == 422
    hold_res = client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "QA check"})
    assert hold_res.status_code == 201
    hold_id = hold_res.get_json()["hold_id"]
    assert is_valid_uuid(hold_id)
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "hold"

    assert client.patch(f"/api/v1/holds/{hold_id}/release", json=["bad"]).status_code == 400
    rel_res = client.patch(f"/api/v1/holds/{hold_id}/release", json={"released_by": "qa_lead"})
    assert rel_res.status_code == 200
    assert rel_res.get_json()["released_at"] is not None
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["status"] == "released"

    assert client.post("/api/v1/holds", json={"lot_id": "123", "reason": "Bad ID"}).status_code == 400


def test_serials_list_produce_link_and_edge_cases(client):
    assert client.post("/api/v1/serials", json={"serial_no": "X"}).status_code == 422

    prefix_bad_date = "PROD-20260230-000001"
    bad_date_serial = f"{prefix_bad_date}-{calculate_check_digit(prefix_bad_date)}"
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": bad_date_serial, "item_id": "ITEM-201", "po_id": "PO-MISSING"},
    ).status_code == 422

    prefix = "PROD-20261230-000099"
    valid_serial = f"{prefix}-{calculate_check_digit(prefix)}"
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-MISSING"},
    ).status_code == 404

    client.post("/api/v1/production-orders", json={"po_id": "PO-SER-01", "item_id": "ITEM-201", "qty_planned": 5})
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-SER-01", "operation_seq": 0},
    ).status_code == 422
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-SER-01", "operation_seq": 20},
    ).status_code == 201
    assert client.post(
        "/api/v1/serials",
        json={"serial_no": valid_serial, "item_id": "ITEM-201", "po_id": "PO-SER-01"},
    ).status_code == 409

    listing = client.get("/api/v1/serials")
    assert listing.status_code == 200
    assert listing.get_json()["count"] == 1

    produce_links = GenealogyLinkModel.query.filter_by(link_type="PRODUCE", serial_no=valid_serial).all()
    assert len(produce_links) == 1
    assert produce_links[0].po_id == "PO-SER-01"
    assert produce_links[0].operation_seq == 20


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
    assert GenealogyLinkModel.query.filter_by(link_type="SHIP", parent_lot_id=lot_id).count() == 1

    # Cumulative over-ship across multiple lines is blocked atomically
    over_ship = client.post("/api/v1/shipments", json={
        "ship_id": "SHIP-API-OVER",
        "customer_id": "CUST-1001",
        "lines": [
            {"lot_id": lot_id, "qty": 50},
            {"lot_id": lot_id, "qty": 30},
        ],
    })
    assert over_ship.status_code == 422
    assert client.get(f"/api/v1/lots/{lot_id}").get_json()["quantity"] == 75.0

    # Partial deduction does not happen when a later line fails validation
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

    # Unknown serial returns 404 (not 409 FK error); shipping serial marks it shipped & blocks re-ship
    assert client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1001",
        "lines": [{"serial_no": "PROD-20261230-000888-0", "qty": 1}],
    }).status_code == 404

    client.post("/api/v1/production-orders", json={"po_id": "PO-SHP-01", "item_id": "ITEM-201", "qty_planned": 2})
    prefix = "PROD-20261230-000055"
    ser = f"{prefix}-{calculate_check_digit(prefix)}"
    client.post("/api/v1/serials", json={"serial_no": ser, "item_id": "ITEM-201", "po_id": "PO-SHP-01"})

    assert client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1001",
        "lines": [{"serial_no": ser, "qty": 1}, {"serial_no": ser, "qty": 1}],
    }).status_code == 409

    ok_ser_ship = client.post("/api/v1/shipments", json={
        "ship_id": "SHIP-SER-001",
        "customer_id": "CUST-1001",
        "lines": [{"serial_no": ser, "qty": 1}],
    })
    assert ok_ser_ship.status_code == 201
    serials_list = client.get("/api/v1/serials").get_json()["serials"]
    assert next(s for s in serials_list if s["serial_no"] == ser)["status"] == "shipped"
    assert GenealogyLinkModel.query.filter_by(link_type="SHIP", serial_no=ser).count() == 1

    # Re-shipping an already shipped serial is blocked with 409
    assert client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1002",
        "lines": [{"serial_no": ser, "qty": 1}],
    }).status_code == 409

    # Held lot and consumed lot are blocked with 409
    client.post("/api/v1/holds", json={"lot_id": lot_id, "reason": "Damage"})
    blocked = client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1001",
        "lines": [{"lot_id": lot_id, "qty": 10}],
    })
    assert blocked.status_code == 409

    consumed_lot_id = client.post("/api/v1/lots", json={
        "item_id": "ITEM-101",
        "lot_number": "LOT-SHIP-ZERO",
        "quantity": 0,
        "unit": "kg",
        "status": "consumed",
    }).get_json()["lot_id"]
    assert client.post("/api/v1/shipments", json={
        "customer_id": "CUST-1001",
        "lines": [{"lot_id": consumed_lot_id, "qty": 1}],
    }).status_code == 409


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

    po_res = client.post(
        "/api/v1/production-orders",
        json={"item_id": "ITEM-201", "qty_planned": 10},
    )
    po_id = po_res.get_json()["po_id"]
    assert po_id.startswith("PO-")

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