import pytest
from sqlalchemy import delete, or_
from traceability.api import create_app
from traceability.db.database import SessionLocal
from traceability.db.models import GenealogyLink, Lot, ProductionOrder, Serial, Shipment, ShipmentLine

def _cleanup() -> None:
    lot_ids = ("ACC-LOT-1", "ACC-LOT-1-S1", "ACC-LOT-1-S2", "ACC-LOT-HOLD", "ACC-LOT-M1", "ACC-LOT-M2", "ACC-LOT-DIFF", "ACC-LOT-MERGED", "ACC-LOT-CLEAN")
    po_ids = ("ACC-PO-1",)
    serial_nos = ("ACC-20261214-000001-9",)
    ship_ids = ("ACC-SHIP-1", "ACC-SHIP-CLEAN")
    with SessionLocal() as session:
        session.execute(delete(ShipmentLine).where(ShipmentLine.ship_id.in_(ship_ids)))
        session.execute(delete(Shipment).where(Shipment.ship_id.in_(ship_ids)))
        session.execute(delete(GenealogyLink).where(or_(GenealogyLink.parent_lot_id.in_(lot_ids), GenealogyLink.child_lot_id.in_(lot_ids), GenealogyLink.po_id.in_(po_ids), GenealogyLink.serial_no.in_(serial_nos))))
        session.execute(delete(Serial).where(Serial.serial_no.in_(serial_nos)))
        session.execute(delete(ProductionOrder).where(ProductionOrder.po_id.in_(po_ids)))
        session.execute(delete(Lot).where(Lot.lot_id.in_(lot_ids)))
        session.commit()

@pytest.fixture()
def client():
    _cleanup()
    app = create_app()
    app.config["TESTING"] = True
    try:
        with app.test_client() as test_client:
            yield test_client
    finally:
        _cleanup()

def test_sprint2_full_acceptance_workflow_t01_to_t08(client):
    assert client.get("/api/v1/health").status_code == 200
    assert client.post("/api/v1/lots", json={"lot_id": "ACC-LOT-1", "item_id": "ACC-STEEL", "lot_number": "ACC-BATCH-01", "quantity": 100, "supplier_id": "SUP-ACC", "supplier_lot_no": "SUP-ACC-01"}).status_code == 201
    assert client.post("/api/v1/lots", json={"item_id": "ACC-STEEL", "lot_number": "ACC-BATCH-01", "quantity": 25, "supplier_id": "SUP-ACC", "supplier_lot_no": "SUP-ACC-02"}).status_code == 422
    assert client.post("/api/v1/lots/ACC-LOT-1/split", json={"parts": [{"quantity": 70}, {"quantity": 20}]}).status_code == 422
    assert client.post("/api/v1/lots/ACC-LOT-1/split", json={"parts": [{"lot_id": "ACC-LOT-1-S1", "quantity": 60}, {"lot_id": "ACC-LOT-1-S2", "quantity": 40}]}).status_code == 201

    assert client.post("/api/v1/lots", json={"lot_id": "ACC-LOT-HOLD", "item_id": "ACC-COPPER", "lot_number": "ACC-BATCH-HOLD", "quantity": 50, "supplier_id": "SUP-ACC", "supplier_lot_no": "SUP-ACC-03"}).status_code == 201
    assert client.post("/api/v1/lots/ACC-LOT-HOLD/hold", json={"reason": "QA check", "qa_ref": "QA-1"}).status_code == 200
    assert client.post("/api/v1/lots/ACC-LOT-HOLD/split", json={"parts": [{"quantity": 25}, {"quantity": 25}]}).status_code == 409
    assert client.post("/api/v1/lots/ACC-LOT-HOLD/release", json={"qa_approval_ref": "QA-REL-1"}).status_code == 200

    for lid, bno, item, sup, qty in (("ACC-LOT-M1", "M-01", "ACC-BRASS", "SUP-ACC", 20), ("ACC-LOT-M2", "M-02", "ACC-BRASS", "SUP-ACC", 30), ("ACC-LOT-DIFF", "D-01", "ACC-ZINC", "SUP-DIFF", 15)):
        assert client.post("/api/v1/lots", json={"lot_id": lid, "item_id": item, "lot_number": bno, "quantity": qty, "supplier_id": sup, "supplier_lot_no": f"SL-{bno}"}).status_code == 201
    assert client.post("/api/v1/lots/merge", json={"source_lot_ids": ["ACC-LOT-M1", "ACC-LOT-DIFF"]}).status_code == 422
    assert client.post("/api/v1/lots/merge", json={"source_lot_ids": ["ACC-LOT-M1", "ACC-LOT-M2"], "target_lot_id": "ACC-LOT-MERGED"}).status_code == 201

    assert client.post("/api/v1/production-orders", json={"po_id": "ACC-PO-1", "item_id": "ACC-GEAR", "qty_planned": 20}).status_code == 201
    assert client.post("/api/v1/production-orders/ACC-PO-1/consume", json={"consumptions": [{"lot_id": "ACC-LOT-1-S1", "qty": 30, "operation_seq": 10}]}).status_code == 201
    assert client.post("/api/v1/serials", json={"serial_no": "ACC-20261214-000001-3", "item_id": "ACC-GEAR", "po_id": "ACC-PO-1", "lot_id": "ACC-LOT-1-S1"}).status_code == 422
    assert client.post("/api/v1/serials", json={"serial_no": "ACC-20261214-000001-9", "item_id": "ACC-GEAR", "po_id": "ACC-PO-1", "lot_id": "ACC-LOT-1-S1"}).status_code == 201
    assert {lt["lot_id"] for lt in client.get("/api/v1/trace/backward/ACC-20261214-000001-9").get_json()["root_raw_lots"]} == {"ACC-LOT-1"}

    assert client.post("/api/v1/shipments", json={"ship_id": "ACC-SHIP-1", "customer_id": "CUST-ALPHA", "lines": [{"serial_no": "ACC-20261214-000001-9"}, {"lot_id": "ACC-LOT-1-S2", "qty": 10}]}).status_code == 201
    assert client.post("/api/v1/lots", json={"lot_id": "ACC-LOT-CLEAN", "item_id": "ACC-STEEL", "lot_number": "ACC-CLEAN-01", "quantity": 40, "supplier_id": "SUP-ACC", "supplier_lot_no": "SUP-CLEAN"}).status_code == 201
    assert client.post("/api/v1/shipments", json={"ship_id": "ACC-SHIP-CLEAN", "customer_id": "CUST-BETA", "lines": [{"lot_id": "ACC-LOT-CLEAN", "qty": 10}]}).status_code == 201

    rec = client.get("/api/v1/recall-scope/ACC-LOT-1").get_json()
    assert rec["impacted_customers"] == ["CUST-ALPHA"]
    assert rec["remaining_stock_qty"] == 60.0
