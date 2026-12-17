from datetime import datetime, timezone

from api import db
from api.models import Lot, ProductionOrder, Serial, GenealogyLink


def create_test_production_order():
    order = ProductionOrder(
        po_id="PO-TEST-HOLD",
        item_id="ITEM-TEST",
        qty_planned=100,
        qty_good=0,
    )
    db.session.add(order)
    db.session.commit()
    return order


def test_consumption_on_hold_returns_409(client, app):
    with app.app_context():
        order = create_test_production_order()

        lot = Lot(
            item_id="ITEM-TEST",
            lot_number="LOT-ON-HOLD-TEST",
            quantity=100,
            unit="kg",
            status="hold",
            received_at=datetime.now(timezone.utc),
        )
        db.session.add(lot)
        db.session.commit()

        po_id = order.po_id
        lot_id = lot.lot_id

    response = client.post(
        f"/api/v1/production-orders/{po_id}/consume",
        json={
            "lot_id": lot_id,
            "operation_seq": 1,
            "qty": 20,
        },
    )

    assert response.status_code == 409

    with app.app_context():
        lot = db.session.get(Lot, lot_id)
        links = db.session.query(GenealogyLink).filter_by(
            parent_lot_id=lot_id,
            link_type="consume",
        ).all()

        assert lot.status == "hold"
        assert float(lot.quantity) == 100.0
        assert len(links) == 0


def test_invalid_serial_check_digit_returns_422(client, app):
    with app.app_context():
        create_test_production_order()

    response = client.post(
        "/api/v1/serials",
        json={
            "serial_no": "1234",
            "item_id": "ITEM-TEST",
            "po_id": "PO-TEST-HOLD",
        },
    )

    assert response.status_code == 422
    assert response.get_json()["error"] == (
        "Invalid serial number check digit"
    )

    with app.app_context():
        serial = db.session.get(Serial, "1234")
        assert serial is None
