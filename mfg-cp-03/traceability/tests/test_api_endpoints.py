from datetime import datetime, timezone

from traceability.database.models import Lot, ProductionOrder


def make_lot(client, number="L-1", quantity=100):
    r = client.post("/api/v1/lots", json={
        "item_id": "STEEL", "lot_number": number,
        "quantity": quantity, "unit": "kg", "supplier_id": "S1",
    })
    assert r.status_code == 201
    return r.get_json()["lot_id"]


def test_t01_split_sums_accepted(api_env):
    client, _ = api_env
    lot_id = make_lot(client)
    r = client.post(f"/api/v1/lots/{lot_id}/split",
                    json={"parts": [{"quantity": 60}, {"quantity": 40}]})
    assert r.status_code == 201
    assert len(r.get_json()["child_lot_ids"]) == 2


def test_t02_invalid_split_is_422_and_changes_nothing(api_env):
    client, Session = api_env
    lot_id = make_lot(client)
    r = client.post(f"/api/v1/lots/{lot_id}/split",
                    json={"parts": [{"quantity": 60}, {"quantity": 30}]})
    assert r.status_code == 422
    with Session() as s:
        lot = s.get(Lot, lot_id)
        assert lot.status == "available"
        assert lot.quantity == 100


def test_duplicate_lot_number_is_422(api_env):
    client, _ = api_env
    make_lot(client)
    r = client.post("/api/v1/lots", json={
        "item_id": "STEEL", "lot_number": "L-1",
        "quantity": 5, "unit": "kg", "supplier_id": "S1",
    })
    assert r.status_code == 422


def test_t03_consumption_on_hold_is_409(api_env):
    client, Session = api_env
    lot_id = make_lot(client)
    with Session() as s:
        s.get(Lot, lot_id).status = "hold"
        s.add(ProductionOrder(
            po_id="PO-1", item_id="FG01", qty_planned=10, qty_good=0,
            started_at=datetime.now(timezone.utc)))
        s.commit()
    r = client.post("/api/v1/production-orders/PO-1/consume",
                    json={"lot_id": lot_id, "operation_seq": 1, "qty": 5})
    assert r.status_code == 409


def test_t07_wrong_check_digit_is_422(api_env):
    client, _ = api_env
    r = client.post("/api/v1/serials", json={
        "serial_no": "FG01-20260115-000001-0",   # correct digit is 9
        "item_id": "FG01", "po_id": "PO-1"})
    assert r.status_code == 422