
import pytest

from app import create_app
from extensions import db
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


def create_lot(client, item_id, lot_number, quantity, supplier_id):
    return client.post("/api/lots", json={
        "item_id": item_id,
        "lot_number": lot_number,
        "quantity": quantity,
        "unit": "kg",
        "supplier_id": supplier_id
    })


def test_add_lot(client):
    response = create_lot(
        client, "ITEM-001", "LOT-001", 100, "SUP-001"
    )

    assert response.status_code == 201
    assert response.json["lot"]["item_id"] == "ITEM-001"
    assert response.json["lot"]["quantity"] == "100.000"


def test_get_all_lots(client):
    create_lot(client, "ITEM-001", "LOT-001", 100, "SUP-001")

    response = client.get("/api/lots")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_get_lot_by_id(client):
    created = create_lot(
        client, "ITEM-001", "LOT-001", 100, "SUP-001"
    )

    lot_id = created.json["lot"]["lot_id"]

    response = client.get("/api/lots/{}".format(lot_id))

    assert response.status_code == 200
    assert response.json["lot_number"] == "LOT-001"


def test_search_lot(client):
    create_lot(client, "ITEM-001", "LOT-001", 100, "SUP-001")

    response = client.get("/api/lots/search?q=LOT-001")

    assert response.status_code == 200
    assert len(response.json) == 1


def test_add_lot_with_invalid_quantity(client):
    response = client.post("/api/lots", json={
        "item_id": "ITEM-001",
        "lot_number": "LOT-002",
        "quantity": -10,
        "unit": "kg",
        "supplier_id": "SUP-001"
    })

    assert response.status_code == 400


def test_add_lot_with_missing_fields(client):
    response = client.post("/api/lots", json={
        "item_id": "ITEM-001",
        "quantity": 100
    })

    assert response.status_code == 400


def test_duplicate_lot(client):
    lot_data = {
        "item_id": "ITEM-001",
        "lot_number": "LOT-001",
        "quantity": 100,
        "unit": "kg",
        "supplier_id": "SUP-001"
    }

    first = client.post("/api/lots", json=lot_data)
    second = client.post("/api/lots", json=lot_data)

    assert first.status_code == 201
    assert second.status_code == 400


def test_split_lot(client):
    parent = create_lot(
        client, "ITEM-002", "LOT-PARENT-001", 100, "SUP-002"
    )

    assert parent.status_code == 201
    parent_id = parent.json["lot"]["lot_id"]

    response = client.post(
        "/api/lots/{}/split".format(parent_id),
        json={
            "child_lots": [
                {
                    "lot_number": "LOT-CHILD-101",
                    "item_id": "ITEM-002",
                    "quantity": 40,
                    "unit": "kg",
                    "supplier_id": "SUP-002"
                },
                {
                    "lot_number": "LOT-CHILD-102",
                    "item_id": "ITEM-002",
                    "quantity": 60,
                    "unit": "kg",
                    "supplier_id": "SUP-002"
                }
            ],
            "reason": "Testing lot split"
        }
    )

    assert response.status_code == 201
    assert len(response.json["child_lots"]) == 2

    quantities = [
        float(lot["quantity"])
        for lot in response.json["child_lots"]
    ]

    assert sum(quantities) == 100


def test_merge_lots(client):
    first = create_lot(
        client, "ITEM-003", "LOT-MERGE-101", 40, "SUP-003"
    )

    second = create_lot(
        client, "ITEM-003", "LOT-MERGE-102", 60, "SUP-003"
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.post("/api/lots/merge", json={
        "lot_ids": [
            first.json["lot"]["lot_id"],
            second.json["lot"]["lot_id"]
        ],
        "new_lot_number": "LOT-MERGED-101",
        "reason": "Testing lot merge"
    })

    assert response.status_code == 201
    assert response.json["merged_lot"]["lot_number"] == "LOT-MERGED-101"
    assert float(response.json["merged_lot"]["quantity"]) == 100


def test_split_and_merge_genealogy(client):
    # Create parent lot
    parent = create_lot(
        client, "ITEM-004", "LOT-PARENT-004", 100, "SUP-004"
    )

    assert parent.status_code == 201
    parent_id = parent.json["lot"]["lot_id"]

    # Split parent lot
    split_response = client.post(
        "/api/lots/{}/split".format(parent_id),
        json={
            "child_lots": [
                {
                    "lot_number": "LOT-CHILD-401",
                    "item_id": "ITEM-004",
                    "quantity": 40,
                    "unit": "kg",
                    "supplier_id": "SUP-004"
                },
                {
                    "lot_number": "LOT-CHILD-402",
                    "item_id": "ITEM-004",
                    "quantity": 60,
                    "unit": "kg",
                    "supplier_id": "SUP-004"
                }
            ],
            "reason": "Testing genealogy split"
        }
    )

    assert split_response.status_code == 201

    child_ids = [
        lot["lot_id"]
        for lot in split_response.json["child_lots"]
    ]

    # Merge child lots
    merge_response = client.post("/api/lots/merge", json={
        "lot_ids": child_ids,
        "new_lot_number": "LOT-MERGED-401",
        "reason": "Testing genealogy merge"
    })

    assert merge_response.status_code == 201

    merged_id = merge_response.json["merged_lot"]["lot_id"]

    # Verify genealogy records
    split_links = GenealogyLink.query.filter_by(
        link_type="split",
        parent_lot_id=parent_id
    ).all()

    merge_links = GenealogyLink.query.filter_by(
        link_type="merge",
        child_lot_id=merged_id
    ).all()

    assert len(split_links) == 2
    assert len(merge_links) == 2

    assert all(
        link.reason == "Testing genealogy split"
        for link in split_links
    )

    assert all(
        link.reason == "Testing genealogy merge"
        for link in merge_links
    )


def test_invalid_split_quantity(client):
    parent = create_lot(
        client, "ITEM-005", "LOT-PARENT-005", 100, "SUP-005"
    )

    parent_id = parent.json["lot"]["lot_id"]

    response = client.post(
        "/api/lots/{}/split".format(parent_id),
        json={
            "child_lots": [
                {
                    "lot_number": "LOT-CHILD-501",
                    "item_id": "ITEM-005",
                    "quantity": 40,
                    "unit": "kg",
                    "supplier_id": "SUP-005"
                },
                {
                    "lot_number": "LOT-CHILD-502",
                    "item_id": "ITEM-005",
                    "quantity": 50,
                    "unit": "kg",
                    "supplier_id": "SUP-005"
                }
            ],
            "reason": "Testing invalid split"
        }
    )

    assert response.status_code == 400
