from datetime import datetime, timezone

from api import db
from api.models import Lot, GenealogyLink


def create_test_lot():
    lot = Lot(
        item_id="ITEM-TEST",
        lot_number="LOT-SPLIT-TEST",
        quantity=100.000,
        unit="kg",
        status="available",
        received_at=datetime.now(timezone.utc),
    )
    db.session.add(lot)
    db.session.commit()
    return lot


def test_split_with_matching_quantities(client, app):
    with app.app_context():
        parent = create_test_lot()
        parent_id = parent.lot_id

    response = client.post(
        f"/api/v1/lots/{parent_id}/split",
        json={
            "parts": [
                {"quantity": 60},
                {"quantity": 40},
            ]
        },
    )

    assert response.status_code == 201

    with app.app_context():
        parent = db.session.get(Lot, parent_id)
        links = db.session.query(GenealogyLink).filter_by(
            parent_lot_id=parent_id,
            link_type="split",
        ).all()

        assert parent.status == "consumed"
        assert len(links) == 2
        assert sum(float(link.qty) for link in links) == 100.0


def test_split_with_mismatched_quantities(client, app):
    with app.app_context():
        parent = create_test_lot()
        parent_id = parent.lot_id

    response = client.post(
        f"/api/v1/lots/{parent_id}/split",
        json={
            "parts": [
                {"quantity": 60},
                {"quantity": 50},
            ]
        },
    )

    assert response.status_code == 422

    with app.app_context():
        parent = db.session.get(Lot, parent_id)
        links = db.session.query(GenealogyLink).filter_by(
            parent_lot_id=parent_id,
            link_type="split",
        ).all()

        assert parent.status == "available"
        assert len(links) == 0
