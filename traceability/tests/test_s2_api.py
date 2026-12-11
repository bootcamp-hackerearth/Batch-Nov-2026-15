import pytest
from sqlalchemy import delete, or_
from traceability.api import create_app
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot, ProductionOrder, Serial, Shipment, ShipmentLine


def _cleanup_test_records() -> None:
    lot_ids = ("TS2-LOT-1", "TS2-LOT-1-S1", "TS2-LOT-1-S2", "TS2-LOT-HOLD")
    po_ids = ("TS2-PO-1",)
    serial_nos = ("TS2-20261211-000001-6",)
    ship_ids = ("TS2-SHIP-1", "TS2-SHIP-2")

    with SessionLocal() as session:
        session.execute(delete(ShipmentLine).where(ShipmentLine.ship_id.in_(ship_ids)))
        session.execute(delete(Shipment).where(Shipment.ship_id.in_(ship_ids)))
        session.execute(
            delete(GenealogyLink).where(
                or_(
                    GenealogyLink.parent_lot_id.in_(lot_ids),
                    GenealogyLink.child_lot_id.in_(lot_ids),
                    GenealogyLink.po_id.in_(po_ids),
                    GenealogyLink.serial_no.in_(serial_nos),
                )
            )
        )
        session.execute(delete(Serial).where(Serial.serial_no.in_(serial_nos)))
        session.execute(delete(ProductionOrder).where(ProductionOrder.po_id.in_(po_ids)))
        session.execute(delete(Lot).where(Lot.lot_id.in_(lot_ids)))
        session.commit()


@pytest.fixture()
def api_client():
    _cleanup_test_records()
    app = create_app()
    app.config["TESTING"] = True
    try:
        with app.test_client() as client:
            yield client
    finally:
        _cleanup_test_records()


def test_s2_t12_and_t15_end_to_end_mysql_api(api_client):
    # 1. S2-T12: Receive lot (201) & reject duplicate R-03 (422)
    res_lot = api_client.post(
        "/api/v1/lots",
        json={
            "lot_id": "TS2-LOT-1",
            "item_id": "TS2-STEEL",
            "lot_number": "BATCH-TS2-01",
            "quantity": 100,
            "unit": "KG",
            "supplier_id": "SUP-TS2",
            "supplier_lot_no": "SUP-LOT-01",
        },
    )
    assert res_lot.status_code == 201

    res_dup = api_client.post(
        "/api/v1/lots",
        json={
            "item_id": "TS2-STEEL",
            "lot_number": "BATCH-TS2-01",
            "quantity": 50,
            "supplier_id": "SUP-TS2",
            "supplier_lot_no": "SUP-LOT-02",
        },
    )
    assert res_dup.status_code == 422
    assert res_dup.get_json()["rule"] == "R-03"

    # 2. S2-T12: Split lot rejects unbalanced sum R-01 (422) & accepts 60/40 split (201)
    res_bad_split = api_client.post(
        "/api/v1/lots/TS2-LOT-1/split",
        json={"parts": [{"quantity": 60}, {"quantity": 30}]},
    )
    assert res_bad_split.status_code == 422
    assert res_bad_split.get_json()["rule"] == "R-01"

    res_split = api_client.post(
        "/api/v1/lots/TS2-LOT-1/split",
        json={
            "parts": [
                {"lot_id": "TS2-LOT-1-S1", "quantity": 60},
                {"lot_id": "TS2-LOT-1-S2", "quantity": 40},
            ]
        },
    )
    assert res_split.status_code == 201
    assert res_split.get_json()["parent_lot"]["status"] == "depleted"

    # Create a held lot and verify R-02 blocks split, consume, and ship (409)
    res_hold = api_client.post(
        "/api/v1/lots",
        json={
            "lot_id": "TS2-LOT-HOLD",
            "item_id": "TS2-COPPER",
            "lot_number": "BATCH-TS2-HOLD",
            "quantity": 80,
            "status": "hold",
            "supplier_id": "SUP-TS2",
            "supplier_lot_no": "SUP-LOT-03",
        },
    )
    assert res_hold.status_code == 201
    assert api_client.post("/api/v1/lots/TS2-LOT-HOLD/split", json={"parts": [{"quantity": 50}, {"quantity": 30}]}).status_code == 409

    # 3. S2-T15: Create PO & consume lot (201), block held lot (409)
    res_po = api_client.post(
        "/api/v1/production-orders",
        json={"po_id": "TS2-PO-1", "item_id": "TS2-FIN", "qty_planned": 50},
    )
    assert res_po.status_code == 201

    res_consume = api_client.post(
        "/api/v1/production-orders/TS2-PO-1/consume",
        json={"consumptions": [{"lot_id": "TS2-LOT-1-S1", "qty": 25, "operation_seq": 10}]},
    )
    assert res_consume.status_code == 201
    assert res_consume.get_json()["consumed_lots"][0]["quantity"] == 35.0
    assert res_consume.get_json()["production_order"]["status"] == "in_progress"

    res_consume_hold = api_client.post(
        "/api/v1/production-orders/TS2-PO-1/consume",
        json={"consumptions": [{"lot_id": "TS2-LOT-HOLD", "qty": 10}]},
    )
    assert res_consume_hold.status_code == 409
    assert res_consume_hold.get_json()["rule"] == "R-02"

    # 4. S2-T15: Serial R-08 check digit rejection (422) & creation (201)
    res_bad_serial = api_client.post(
        "/api/v1/serials",
        json={
            "serial_no": "TS2-20261211-000001-9",
            "item_id": "TS2-FIN",
            "po_id": "TS2-PO-1",
            "lot_id": "TS2-LOT-1-S1",
        },
    )
    assert res_bad_serial.status_code == 422
    assert res_bad_serial.get_json()["rule"] == "R-08"

    res_serial = api_client.post(
        "/api/v1/serials",
        json={
            "serial_no": "TS2-20261211-000001-6",
            "item_id": "TS2-FIN",
            "po_id": "TS2-PO-1",
            "lot_id": "TS2-LOT-1-S1",
        },
    )
    assert res_serial.status_code == 201

    # 5. S2-T15: Shipment creation (201) & held lot block (409)
    res_ship = api_client.post(
        "/api/v1/shipments",
        json={
            "ship_id": "TS2-SHIP-1",
            "customer_id": "CUST-ACME",
            "lines": [
                {"serial_no": "TS2-20261211-000001-6"},
                {"lot_id": "TS2-LOT-1-S2", "qty": 15},
            ],
        },
    )
    assert res_ship.status_code == 201
    assert len(res_ship.get_json()["lines"]) == 2

    res_ship_hold = api_client.post(
        "/api/v1/shipments",
        json={
            "ship_id": "TS2-SHIP-2",
            "customer_id": "CUST-ACME",
            "lines": [{"lot_id": "TS2-LOT-HOLD", "qty": 5}],
        },
    )
    assert res_ship_hold.status_code == 409
    assert res_ship_hold.get_json()["rule"] == "R-02"
