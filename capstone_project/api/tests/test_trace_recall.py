from datetime import date, datetime, timezone

from api import db
from api.models import (
    Lot,
    ProductionOrder,
    Serial,
    GenealogyLink,
    Shipment,
    ShipmentLine,
)

def add_lot(lot_number, quantity=100):
    lot = Lot(
        item_id="ITEM-TEST",
        lot_number=lot_number,
        quantity=quantity,
        unit="kg",
        status="available",
        received_at=datetime.now(timezone.utc),
    )
    db.session.add(lot)
    db.session.flush()
    return lot


def add_order(po_id):
    order = ProductionOrder(
        po_id=po_id,
        item_id="ITEM-TEST",
        qty_planned=100,
        qty_good=0,
    )
    db.session.add(order)
    return order


def add_serial(serial_no, po_id):
    serial = Serial(
        serial_no=serial_no,
        item_id="ITEM-TEST",
        po_id=po_id,
        produced_at=datetime.now(timezone.utc),
        status="produced",
    )
    db.session.add(serial)
    return serial


def add_shipment(ship_id, customer_id):
    shipment = Shipment(
        ship_id=ship_id,
        customer_id=customer_id,
        ship_date=date.today(),
    )
    db.session.add(shipment)
    return shipment


def test_backward_trace_returns_source_lots_and_order(client, app):
    with app.app_context():
        lot_a = add_lot("LOT-A")
        lot_b = add_lot("LOT-B")
        add_order("PO1")
        add_serial("S1", "PO1")

        db.session.add_all([
            GenealogyLink(
                link_type="consume",
                parent_lot_id=lot_a.lot_id,
                po_id="PO1",
                qty=30,
            ),
            GenealogyLink(
                link_type="consume",
                parent_lot_id=lot_b.lot_id,
                po_id="PO1",
                qty=20,
            ),
        ])
        db.session.commit()

        lot_a_id = lot_a.lot_id
        lot_b_id = lot_b.lot_id

    response = client.get("/api/v1/trace/backward?serial=S1")

    assert response.status_code == 200
    result = response.get_json()

    assert set(result["lots"]) == {lot_a_id, lot_b_id}
    assert result["production_orders"] == ["PO1"]


def test_forward_trace_returns_orders_serials_and_shipments(client, app):
    with app.app_context():
        lot_a = add_lot("LOT-FORWARD-A")
        add_order("PO1")

        add_serial("S1", "PO1")
        add_serial("S2", "PO1")

        add_shipment("SHIP-C1", "C1")
        add_shipment("SHIP-C2", "C2")

        db.session.add(
            GenealogyLink(
                link_type="consume",
                parent_lot_id=lot_a.lot_id,
                po_id="PO1",
                qty=100,
            )
        )

        db.session.add_all([
            ShipmentLine(
                ship_id="SHIP-C1",
                serial_no="S1",
                qty=1,
            ),
            ShipmentLine(
                ship_id="SHIP-C2",
                serial_no="S2",
                qty=1,
            ),
        ])
        db.session.commit()

        lot_id = lot_a.lot_id

    response = client.get(
        f"/api/v1/trace/forward?lot={lot_id}"
    )

    assert response.status_code == 200
    result = response.get_json()

    assert result["production_orders"] == ["PO1"]
    assert set(result["serials"]) == {"S1", "S2"}
    assert set(result["shipments"]) == {"SHIP-C1", "SHIP-C2"}
    assert set(result["customers"]) == {"C1", "C2"}


def test_recall_scope_excludes_unrelated_branch(client, app):
    with app.app_context():
        lot_a = add_lot("LOT-RECALL-A", 20)
        lot_b = add_lot("LOT-RECALL-B", 30)
        unrelated_lot = add_lot("LOT-UNRELATED-C", 50)

        add_order("PO1")
        add_order("PO2")

        add_serial("S1", "PO1")
        add_serial("S9", "PO2")
        add_serial("S10", "PO2")

        add_shipment("SHIP-UNRELATED", "C3")

        db.session.add_all([
            GenealogyLink(
                link_type="split",
                parent_lot_id=lot_a.lot_id,
                child_lot_id=lot_b.lot_id,
                qty=30,
            ),
            GenealogyLink(
                link_type="consume",
                parent_lot_id=lot_b.lot_id,
                po_id="PO1",
                qty=10,
            ),
            GenealogyLink(
                link_type="consume",
                parent_lot_id=unrelated_lot.lot_id,
                po_id="PO2",
                qty=10,
            ),
            ShipmentLine(
                ship_id="SHIP-UNRELATED",
                serial_no="S10",
                qty=1,
            ),
        ])
        db.session.commit()

    response = client.get(
        "/api/v1/recall-scope?lot_number=LOT-RECALL-A"
    )

    assert response.status_code == 200
    result = response.get_json()

    assert "S1" in result["serials"]
    assert "S9" not in result["serials"]
    assert "S10" not in result["serials"]
    assert "SHIP-UNRELATED" not in result["shipments"]
    assert "C3" not in result["customers"]
    assert result["in_stock_qty"] == 50.0
