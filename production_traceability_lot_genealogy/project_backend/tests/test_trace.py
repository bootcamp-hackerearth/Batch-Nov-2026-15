
import pytest
from decimal import Decimal

from app import create_app
from extensions import db
from models.lot import Lot
from models.genealogy_link import GenealogyLink


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    })

    with app.app_context():
        db.create_all()

        with app.test_client() as test_client:
            yield test_client

        db.session.remove()
        db.drop_all()


def create_lot(lot_id, lot_number):
    lot = Lot(
        lot_id=lot_id,
        item_id="RAW-001",
        lot_number=lot_number,
        quantity=Decimal("100.000"),
        unit="kg",
        status="available",
        supplier_id="SUP-001",
    )

    db.session.add(lot)
    db.session.commit()

    return lot_id


def create_genealogy_link(parent_id, child_id):
    link = GenealogyLink(
        link_type="split",
        parent_lot_id=parent_id,
        child_lot_id=child_id,
        qty=Decimal("10.000"),
        reason="Traceability test",
    )

    db.session.add(link)
    db.session.commit()


@pytest.fixture
def genealogy_data(client):
    create_lot("LOT-A", "RAW-LOT-A")
    create_lot("LOT-B", "RAW-LOT-B")
    create_lot("LOT-C", "RAW-LOT-C")

    create_genealogy_link("LOT-A", "LOT-B")
    create_genealogy_link("LOT-B", "LOT-C")

    return {
        "parent": "LOT-A",
        "middle": "LOT-B",
        "child": "LOT-C",
    }


def test_backward_trace(client, genealogy_data):
    response = client.get("/api/trace/backward/LOT-C")

    assert response.status_code == 200

    data = response.get_json()

    lot_ids = [lot["lot_id"] for lot in data["lots"]]

    assert "LOT-A" in lot_ids
    assert "LOT-B" in lot_ids
    assert "LOT-C" in lot_ids


def test_forward_trace(client, genealogy_data):
    response = client.get("/api/trace/forward/LOT-A")

    assert response.status_code == 200

    data = response.get_json()

    lot_ids = [lot["lot_id"] for lot in data["lots"]]

    assert "LOT-A" in lot_ids
    assert "LOT-B" in lot_ids
    assert "LOT-C" in lot_ids


def test_recall_scope(client, genealogy_data):
    response = client.get("/api/trace/recall/LOT-A")

    assert response.status_code == 200

    data = response.get_json()

    assert data["target_lot_id"] == "LOT-A"
    assert data["affected_lot_count"] == 3
    assert len(data["genealogy_links"]) == 2


def test_backward_trace_lot_not_found(client):
    response = client.get("/api/trace/backward/INVALID-LOT")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Lot not found"


def test_forward_trace_lot_not_found(client):
    response = client.get("/api/trace/forward/INVALID-LOT")

    assert response.status_code == 404


def test_recall_scope_lot_not_found(client):
    response = client.get("/api/trace/recall/INVALID-LOT")

    assert response.status_code == 404
