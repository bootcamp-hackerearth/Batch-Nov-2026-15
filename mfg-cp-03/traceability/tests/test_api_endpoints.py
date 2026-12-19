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
    with Session() as s:
        lot = s.get(Lot, lot_id)
        assert lot.quantity == 100
        assert lot.status == "hold"


def test_t07_wrong_check_digit_is_422(api_env):
    client, _ = api_env
    r = client.post("/api/v1/serials", json={
        "serial_no": "FG01-20260115-000001-0",   # correct digit is 9
        "item_id": "FG01", "po_id": "PO-1"})
    assert r.status_code == 422



def test_place_lot_on_hold(api_env):
    client, Session = api_env
    lot_id = make_lot(client)

    response = client.post(
        f"/api/v1/lots/{lot_id}/hold",
        json={"reason": "Quality inspection"}
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "hold"

    with Session() as session:
        lot = session.get(Lot, lot_id)
        assert lot.status == "hold"


def test_place_consumed_lot_on_hold_returns_409(api_env):
    client, Session = api_env
    lot_id = make_lot(client)

    with Session() as session:
        lot = session.get(Lot, lot_id)
        lot.status = "consumed"
        session.commit()

    response = client.post(
        f"/api/v1/lots/{lot_id}/hold",
        json={"reason": "Quality inspection"}
    )

    assert response.status_code == 409


def test_place_unknown_lot_on_hold_returns_404(api_env):
    client, _ = api_env

    response = client.post(
        "/api/v1/lots/UNKNOWN-LOT/hold",
        json={"reason": "Quality inspection"}
    )

    assert response.status_code == 404



def test_release_lot_from_hold(api_env):
    client, Session = api_env
    lot_id = make_lot(client)

    # First place the lot on hold.
    hold_response = client.post(
        f"/api/v1/lots/{lot_id}/hold",
        json={"reason": "Quality inspection"}
    )
    assert hold_response.status_code == 200

    # Then release it with an approval reference.
    response = client.post(
        f"/api/v1/lots/{lot_id}/release",
        json={"quality_approval_ref": "QA-APPROVAL-001"}
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "released"

    with Session() as session:
        lot = session.get(Lot, lot_id)
        assert lot.status == "released"


def test_release_lot_without_approval_reference_returns_422(api_env):
    client, _ = api_env
    lot_id = make_lot(client)

    client.post(
        f"/api/v1/lots/{lot_id}/hold",
        json={"reason": "Quality inspection"}
    )

    response = client.post(
        f"/api/v1/lots/{lot_id}/release",
        json={}
    )

    assert response.status_code == 422


def test_release_lot_not_on_hold_returns_409(api_env):
    client, _ = api_env
    lot_id = make_lot(client)

    response = client.post(
        f"/api/v1/lots/{lot_id}/release",
        json={"quality_approval_ref": "QA-APPROVAL-001"}
    )

    assert response.status_code == 409
