import pytest


@pytest.fixture
def sample_raw_lot() -> dict:
    return {
        "lot_id": "LOT-001",
        "item_id": "STEEL-01",
        "supplier_id": "SUP-A",
        "lot_number": "BATCH-101",
        "qty": 100.0,
        "status": "available",
    }


@pytest.fixture
def factory_genealogy_state() -> dict:
    return {
        "lots": {
            "LOT-001": {"lot_id": "LOT-001", "item_id": "STEEL-01", "qty": 0.0, "status": "consumed"},
            "LOT-001-S1": {"lot_id": "LOT-001-S1", "item_id": "STEEL-01", "qty": 20.0, "status": "available"},
            "LOT-001-S2": {"lot_id": "LOT-001-S2", "item_id": "STEEL-01", "qty": 40.0, "status": "available"},
            "FIN-501": {
                "lot_id": "FIN-501",
                "item_id": "GEAR-X",
                "qty": 30.0,
                "status": "available",
                "serial_numbers": ["PROD-20261202-000001-6"],
            },
        },
        "genealogy_links": [
            {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
            {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S2", "qty": 40.0},
            {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0, "po_id": "PO-2026-01"},
        ],
        "shipments": {
            "SHIP-01": {
                "ship_id": "SHIP-01",
                "customer_id": "CUST-ACME",
                "lot_id": "FIN-501",
                "qty": 20.0,
                "serial_no": "PROD-20261202-000001-6",
            },
            "SHIP-02": {
                "ship_id": "SHIP-02",
                "customer_id": "CUST-BETA",
                "lot_id": "FIN-999",
                "qty": 10.0,
            },
        },
    }