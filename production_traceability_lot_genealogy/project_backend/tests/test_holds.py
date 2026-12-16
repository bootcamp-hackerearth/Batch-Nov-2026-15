
import pytest

from app import create_app
from extensions import db
from models.lot import Lot
from models.lot_hold import LotHold
from models.genealogy_link import GenealogyLink


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False
    })

    with app.app_context():
        db.create_all()

        with app.test_client() as test_client:
            yield test_client

        db.session.remove()
        db.drop_all()


def create_lot(client):
    response = client.post("/api/lots", json={
        "item_id": "RAW-001",
        "lot_number": "RAW-LOT-001",
        "quantity": 50,
        "unit": "kg",
        "supplier_id": "SUP-001"
    })

    assert response.status_code == 201
    return response.json["lot"]["lot_id"]


def place_hold(client, lot_id):
    return client.post(
        "/api/holds/lots/" + lot_id,
        json={
            "hold_reason": "Quality inspection failure",
            "inspection_reference": "QC-001"
        }
    )


def test_place_lot_on_hold(client):
    lot_id = create_lot(client)

    response = place_hold(client, lot_id)

    assert response.status_code == 201
    assert response.json["hold"]["lot_id"] == lot_id
    assert response.json["hold"]["hold_reason"] == (
        "Quality inspection failure"
    )


def test_lot_status_changes_to_hold(client):
    lot_id = create_lot(client)

    place_hold(client, lot_id)

    lot = db.session.get(Lot, lot_id)

    assert lot.status == "hold"


def test_hold_requires_reason(client):
    lot_id = create_lot(client)

    response = client.post(
        "/api/holds/lots/" + lot_id,
        json={
            "hold_reason": "",
            "inspection_reference": "QC-001"
        }
    )

    assert response.status_code == 400


def test_hold_requires_inspection_reference(client):
    lot_id = create_lot(client)

    response = client.post(
        "/api/holds/lots/" + lot_id,
        json={
            "hold_reason": "Quality issue",
            "inspection_reference": ""
        }
    )

    assert response.status_code == 400


def test_duplicate_active_hold_rejected(client):
    lot_id = create_lot(client)

    first = place_hold(client, lot_id)
    second = place_hold(client, lot_id)

    assert first.status_code == 201
    assert second.status_code == 400


def test_release_requires_quality_approval(client):
    lot_id = create_lot(client)
    response = place_hold(client, lot_id)

    hold_id = response.json["hold"]["hold_id"]

    release = client.post(
        "/api/holds/" + hold_id + "/release",
        json={
            "quality_approval_reference": "",
            "release_reason": "Inspection passed"
        }
    )

    assert release.status_code == 422


def test_release_lot_hold(client):
    lot_id = create_lot(client)
    response = place_hold(client, lot_id)

    hold_id = response.json["hold"]["hold_id"]

    release = client.post(
        "/api/holds/" + hold_id + "/release",
        json={
            "quality_approval_reference": "QA-APP-001",
            "release_reason": "Quality inspection passed"
        }
    )

    assert release.status_code == 200
    assert release.json["hold"]["quality_approval_reference"] == (
        "QA-APP-001"
    )
    assert release.json["hold"]["released_at"] is not None

    lot = db.session.get(Lot, lot_id)
    assert lot.status == "released"


def test_already_released_hold_cannot_be_released_again(client):
    lot_id = create_lot(client)
    response = place_hold(client, lot_id)

    hold_id = response.json["hold"]["hold_id"]

    first = client.post(
        "/api/holds/" + hold_id + "/release",
        json={
            "quality_approval_reference": "QA-APP-001",
            "release_reason": "Inspection passed"
        }
    )

    second = client.post(
        "/api/holds/" + hold_id + "/release",
        json={
            "quality_approval_reference": "QA-APP-002",
            "release_reason": "Second release attempt"
        }
    )

    assert first.status_code == 200
    assert second.status_code == 400


def test_view_lot_hold_history(client):
    lot_id = create_lot(client)

    place_hold(client, lot_id)

    response = client.get(
        "/api/holds/lots/" + lot_id
    )

    assert response.status_code == 200
    assert len(response.json) == 1


def test_hold_does_not_modify_existing_genealogy(client):
    lot_id = create_lot(client)

    before_count = GenealogyLink.query.count()

    response = place_hold(client, lot_id)

    after_count = GenealogyLink.query.count()

    assert response.status_code == 201
    assert before_count == after_count


def test_consumed_lot_cannot_be_placed_on_hold(client):
    lot_id = create_lot(client)

    lot = db.session.get(Lot, lot_id)
    lot.status = "consumed"
    db.session.commit()

    response = place_hold(client, lot_id)

    assert response.status_code == 400


def test_hold_record_not_found(client):
    response = client.post(
        "/api/holds/INVALID-HOLD-ID/release",
        json={
            "quality_approval_reference": "QA-001",
            "release_reason": "Inspection passed"
        }
    )

    assert response.status_code == 400
