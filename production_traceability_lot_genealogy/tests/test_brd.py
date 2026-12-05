
import pytest

from lots.lot_management import split_lot, add_lot, record_genealogy
from production.production_management import create_order
from shipments.shipment_management import create_shipment
from serials.serial_management import validate_serial, register_serial
from serials.serial_management import generate_serials
from shipments.shipment_management import (
    create_shipment,
    create_bulk_lot_shipment
)
from trace.traceability import (
    forward_trace,
    recall_scope,
    get_descendant_lots,
    get_affected_records
)


# -----------------------------
# BRD-01: Split quantity rules
# -----------------------------

def test_brd_01_valid_split(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-01",
            "material": "Steel",
            "item_id": "STEEL-001",
            "lot_number": "BATCH-01",
            "quantity": 100,
            "unit": "kg",
            "supplier_id": "SUP-01",
            "supplier_lot_no": "SUP-BATCH-01",
            "status": "Available"
        }],
        "genealogy_links": []
    }

    inputs = iter([
        "LOT-01", "2",
        "CHILD-01", "60",
        "CHILD-02", "40",
        "Testing split"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    split_lot(data)

    children = [
        lot for lot in data["lots"]
        if lot.get("parent_lot_id") == "LOT-01"
    ]

    assert len(children) == 2
    assert sum(lot["quantity"] for lot in children) == 100
    assert all(lot["quantity"] > 0 for lot in children)
    assert data["lots"][0]["quantity"] == 0
    assert data["lots"][0]["status"] == "Consumed"


def test_brd_01_negative_split_rejected(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-02",
            "material": "Steel",
            "item_id": "STEEL-001",
            "lot_number": "BATCH-02",
            "quantity": 100,
            "unit": "kg",
            "supplier_id": "SUP-01",
            "supplier_lot_no": "SUP-BATCH-02",
            "status": "Available"
        }],
        "genealogy_links": []
    }

    inputs = iter([
        "LOT-02", "2",
        "CHILD-03", "-10"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    split_lot(data)

    assert len(data["lots"]) == 1
    assert data["lots"][0]["quantity"] == 100
    assert data["genealogy_links"] == []


def test_brd_01_incorrect_split_total_rejected(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-03",
            "material": "Steel",
            "item_id": "STEEL-001",
            "lot_number": "BATCH-03",
            "quantity": 100,
            "unit": "kg",
            "supplier_id": "SUP-01",
            "supplier_lot_no": "SUP-BATCH-03",
            "status": "Available"
        }],
        "genealogy_links": []
    }

    inputs = iter([
        "LOT-03", "2",
        "CHILD-04", "60",
        "CHILD-05", "50"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    split_lot(data)

    assert len(data["lots"]) == 1
    assert data["lots"][0]["quantity"] == 100
    assert data["genealogy_links"] == []


# ---------------------------------
# BRD-02: Held lots cannot be used
# ---------------------------------

def test_brd_02_held_lot_cannot_be_consumed(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-HOLD",
            "quantity": 100,
            "status": "Hold"
        }],
        "orders": [],
        "consumptions": []
    }

    inputs = iter(["PO-HOLD", "LOT-HOLD"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_order(data)

    assert data["orders"] == []
    assert data["lots"][0]["quantity"] == 100


def test_brd_02_held_lot_cannot_be_shipped(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-HOLD",
            "quantity": 100,
            "status": "Hold"
        }],
        "serials": [{
            "serial_no": "STEEL-20261205-000001-9",
            "order_id": "PO-01",
            "lot_id": "LOT-HOLD",
            "shipped": False
        }],
        "shipments": []
    }

    inputs = iter([
        "SHIP-01",
        "STEEL-20261205-000001-9",
        "CUSTOMER-01"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_shipment(data)

    assert data["shipments"] == []
    assert data["serials"][0]["shipped"] is False


# --------------------------------------------
# BRD-03: Lot uniqueness per item and supplier
# --------------------------------------------

def test_brd_03_duplicate_lot_rejected(monkeypatch):
    data = {
        "lots": [{
            "lot_id": "LOT-01",
            "item_id": "STEEL-001",
            "supplier_id": "SUP-01",
            "lot_number": "BATCH-01"
        }]
    }

    inputs = iter([
        "Steel",
        "STEEL-001",
        "BATCH-01",
        "100",
        "kg",
        "SUP-01",
        "SUP-BATCH-02"
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    add_lot(data)

    assert len(data["lots"]) == 1


# --------------------------------------------
# BRD-04: Genealogy must be append-only
# --------------------------------------------

def test_brd_04_genealogy_correction_appends_new_link():
    original_link = {
        "link_id": "LINK-01",
        "link_type": "SPLIT",
        "parent_lot_id": "LOT-01",
        "child_lot_id": "LOT-02",
        "quantity": 50,
        "reason": "Original split"
    }

    data = {
        "genealogy_links": [original_link.copy()]
    }

    original_snapshot = original_link.copy()

    # Record a correction as a new genealogy link
    record_genealogy(
        data,
        "CORRECTION",
        "LOT-01",
        "LOT-02",
        50,
        "Correction reason"
    )

    assert len(data["genealogy_links"]) == 2
    assert data["genealogy_links"][0] == original_snapshot
    assert data["genealogy_links"][1]["reason"] == "Correction reason"


# ------------------------------------------------
# BRD-05: Forward trace must include shipped serials
# ------------------------------------------------

def test_brd_05_forward_trace_includes_shipped_serial(
    monkeypatch, capsys
):
    data = {
        "lots": [{
            "lot_id": "LOT-A",
            "status": "Available"
        }],
        "genealogy_links": [],
        "orders": [{
            "order_id": "PO-01",
            "lot_id": "LOT-A"
        }],
        "serials": [{
            "serial_no": "SERIAL-01",
            "order_id": "PO-01",
            "lot_id": "LOT-A",
            "shipped": True
        }],
        "shipments": [{
            "shipment_id": "SHIP-01",
            "serial_no": "SERIAL-01",
            "customer_id": "CUSTOMER-01"
        }]
    }

    monkeypatch.setattr("builtins.input", lambda _: "LOT-A")

    forward_trace(data)

    output = capsys.readouterr().out

    assert "SERIAL-01" in output
    assert "SHIP-01" in output
    assert "CUSTOMER-01" in output


# ------------------------------------------------
# BRD-06: Recall must exclude unrelated shipments
# ------------------------------------------------

def test_brd_06_recall_excludes_unrelated_shipments(
    monkeypatch, capsys
):
    data = {
        "lots": [
            {"lot_id": "LOT-A", "quantity": 100, "status": "Available"},
            {"lot_id": "LOT-B", "quantity": 50, "status": "Available"},
            {"lot_id": "LOT-C", "quantity": 75, "status": "Available"}
        ],
        "genealogy_links": [{
            "link_type": "SPLIT",
            "parent_lot_id": "LOT-A",
            "child_lot_id": "LOT-B"
        }],
        "orders": [
            {"order_id": "PO-01", "lot_id": "LOT-B"},
            {"order_id": "PO-02", "lot_id": "LOT-C"}
        ],
        "serials": [
            {
                "serial_no": "SERIAL-A",
                "order_id": "PO-01",
                "lot_id": "LOT-B",
                "shipped": True
            },
            {
                "serial_no": "SERIAL-C",
                "order_id": "PO-02",
                "lot_id": "LOT-C",
                "shipped": True
            }
        ],
        "shipments": [
            {
                "shipment_id": "SHIP-A",
                "serial_no": "SERIAL-A",
                "customer_id": "CUSTOMER-A"
            },
            {
                "shipment_id": "SHIP-C",
                "serial_no": "SERIAL-C",
                "customer_id": "CUSTOMER-C"
            }
        ]
    }

    monkeypatch.setattr("builtins.input", lambda _: "LOT-A")

    recall_scope(data)

    output = capsys.readouterr().out

    assert "SERIAL-A" in output
    assert "SHIP-A" in output
    assert "CUSTOMER-A" in output

    assert "SERIAL-C" not in output
    assert "SHIP-C" not in output
    assert "CUSTOMER-C" not in output


# ------------------------------------------------
# BRD-07: 12-month / 1-million-link performance
# ------------------------------------------------

def test_brd_07_trace_one_million_genealogy_links():
    import time

    from trace.traceability import (
        get_descendant_lots,
        build_genealogy_indexes
    )

    links = [
        {
            "parent_lot_id": "ROOT",
            "child_lot_id": "LOT-" + str(number)
        }
        for number in range(1, 1_000_001)
    ]

    data = {"genealogy_links": links}

    start = time.perf_counter()

    indexes = build_genealogy_indexes(data)

    reached = get_descendant_lots(
        data,
        "ROOT",
        indexes
    )

    elapsed = time.perf_counter() - start

    print("\n===== BRD-07 PERFORMANCE =====")
    print("Total genealogy links:", len(links))
    print("Reached lots:", len(reached))
    print("Execution time:", round(elapsed, 2), "seconds")
    print("SLA limit: 300 seconds")

    assert len(reached) == 1_000_001
    assert elapsed < 300

    print("BRD-07: PASSED")


def test_manual_registration_rejects_invalid_check_digit(
    monkeypatch, capsys
):
    data = {
        "serials": [],
        "orders": [
            {"order_id": "ORD-001", "lot_id": "LOT-001"}
        ]
    }

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "STEEL-20261205-000001-0"
    )

    register_serial(data)

    output = capsys.readouterr().out

    assert "rejected" in output.lower()
    assert len(data["serials"]) == 0


def test_manual_registration_accepts_valid_serial(
    monkeypatch, capsys
):
    data = {
        "serials": [],
        "orders": [
            {"order_id": "ORD-001", "lot_id": "LOT-001"}
        ]
    }

    inputs = iter([
        "STEEL-20261205-000001-9",
        "ORD-001"
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(inputs)
    )

    register_serial(data)

    output = capsys.readouterr().out

    assert "registered successfully" in output.lower()
    assert len(data["serials"]) == 1
    assert data["serials"][0]["serial_no"] == (
        "STEEL-20261205-000001-9"
    )
    assert data["serials"][0]["order_id"] == "ORD-001"
    assert data["serials"][0]["lot_id"] == "LOT-001"


def test_manual_registration_rejects_duplicate(
    monkeypatch, capsys
):
    serial_no = "STEEL-20261205-000001-9"

    data = {
        "serials": [{"serial_no": serial_no}],
        "orders": []
    }

    monkeypatch.setattr(
        "builtins.input",
        lambda _: serial_no
    )

    register_serial(data)

    output = capsys.readouterr().out

    assert "already exists" in output.lower()
    assert len(data["serials"]) == 1


def test_manual_registration_rejects_unknown_order(
    monkeypatch, capsys
):
    data = {
        "serials": [],
        "orders": []
    }

    inputs = iter([
        "STEEL-20261205-000001-9",
        "ORD-999"
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(inputs)
    )

    register_serial(data)

    output = capsys.readouterr().out

    assert "production order not found" in output.lower()
    assert len(data["serials"]) == 0

# ------------------------------------------------
# BRD-08: Invalid check digit rejected at registration
# ------------------------------------------------

def test_brd_08_invalid_check_digit_rejected(
    monkeypatch, capsys
):
    data = {
        "serials": []
    }

    invalid_serial = "STEEL-20261205-000001-0"

    monkeypatch.setattr(
        "builtins.input",
        lambda _: invalid_serial
    )

    register_serial(data)

    output = capsys.readouterr().out

    assert "rejected" in output.lower()
    assert data["serials"] == []


def test_brd_08_valid_check_digit_accepted_by_validator():
    assert validate_serial("STEEL-20261205-000001-9") is True


def test_brd_08_valid_manual_serial_registration(monkeypatch, capsys):
    from serials.serial_management import register_serial

    data = {
        "serials": [],
        "orders": [
            {
                "order_id": "ORD-001",
                "lot_id": "LOT-001"
            }
        ]
    }

    inputs = iter([
        "STEEL-20261205-000001-9",
        "ORD-001"
    ])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    register_serial(data)

    output = capsys.readouterr().out

    assert "registered successfully" in output.lower()
    assert len(data["serials"]) == 1
    assert data["serials"][0]["serial_no"] == "STEEL-20261205-000001-9"
    assert data["serials"][0]["order_id"] == "ORD-001"
    

# ------------------------------------------------
# BRD-09: Bulk Lot Shipping (F-05, R-02)
# ------------------------------------------------

def test_brd_09_successful_bulk_lot_shipment(monkeypatch):
    data = {
        "lots": [
            {"lot_id": "LOT-01", "status": "Available"}
        ],
        "serials": [
            {"serial_no": "SERIAL-01", "lot_id": "LOT-01", "shipped": False},
            {"serial_no": "SERIAL-02", "lot_id": "LOT-01", "shipped": False},
            {"serial_no": "SERIAL-03", "lot_id": "LOT-01", "shipped": False}
        ],
        "shipments": []
    }

    inputs = iter([
        "SHIP-BULK-01",
        "LOT-01",
        "2",
        "CUSTOMER-01"
    ])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_bulk_lot_shipment(data)

    assert len(data["shipments"]) == 2
    assert all(
        item["shipment_id"] == "SHIP-BULK-01"
        for item in data["shipments"]
    )
    assert all(
        item["customer_id"] == "CUSTOMER-01"
        for item in data["shipments"]
    )

    assert data["serials"][0]["shipped"] is True
    assert data["serials"][1]["shipped"] is True
    assert data["serials"][2]["shipped"] is False


def test_brd_09_bulk_shipment_rejects_held_lot(
    monkeypatch, capsys
):
    data = {
        "lots": [
            {"lot_id": "LOT-HOLD", "status": "Hold"}
        ],
        "serials": [
            {"serial_no": "SERIAL-01", "lot_id": "LOT-HOLD", "shipped": False}
        ],
        "shipments": []
    }

    inputs = iter(["SHIP-02", "LOT-HOLD"])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_bulk_lot_shipment(data)

    output = capsys.readouterr().out

    assert "hold" in output.lower()
    assert data["shipments"] == []
    assert data["serials"][0]["shipped"] is False


def test_brd_09_bulk_shipment_rejects_insufficient_quantity(
    monkeypatch, capsys
):
    data = {
        "lots": [
            {"lot_id": "LOT-01", "status": "Available"}
        ],
        "serials": [
            {"serial_no": "SERIAL-01", "lot_id": "LOT-01", "shipped": False}
        ],
        "shipments": []
    }

    inputs = iter([
        "SHIP-03",
        "LOT-01",
        "2"
    ])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_bulk_lot_shipment(data)

    output = capsys.readouterr().out

    assert "insufficient" in output.lower()
    assert data["shipments"] == []
    assert data["serials"][0]["shipped"] is False


def test_brd_09_bulk_shipment_excludes_already_shipped_serials(
    monkeypatch
):
    data = {
        "lots": [
            {"lot_id": "LOT-01", "status": "Available"}
        ],
        "serials": [
            {"serial_no": "SERIAL-01", "lot_id": "LOT-01", "shipped": True},
            {"serial_no": "SERIAL-02", "lot_id": "LOT-01", "shipped": False},
            {"serial_no": "SERIAL-03", "lot_id": "LOT-01", "shipped": False}
        ],
        "shipments": []
    }

    inputs = iter([
        "SHIP-04",
        "LOT-01",
        "2",
        "CUSTOMER-01"
    ])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    create_bulk_lot_shipment(data)

    assert len(data["shipments"]) == 2

    shipped_numbers = {
        item["serial_no"] for item in data["shipments"]
    }

    assert "SERIAL-01" not in shipped_numbers
    assert "SERIAL-02" in shipped_numbers
    assert "SERIAL-03" in shipped_numbers


def test_brd_09_bulk_shipment_rejects_duplicate_shipment_id(
    monkeypatch, capsys
):
    data = {
        "lots": [
            {"lot_id": "LOT-01", "status": "Available"}
        ],
        "serials": [
            {"serial_no": "SERIAL-01", "lot_id": "LOT-01", "shipped": False}
        ],
        "shipments": [
            {
                "shipment_id": "SHIP-05",
                "serial_no": "OLD-SERIAL"
            }
        ]
    }

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "SHIP-05"
    )

    create_bulk_lot_shipment(data)

    output = capsys.readouterr().out

    assert "already exists" in output.lower()
    assert len(data["shipments"]) == 1
    assert data["serials"][0]["shipped"] is False


# BRD-10: Serial Product Code Length Validation

def test_brd_10_accepts_four_character_product_code():
    serial = next(generate_serials("BATT", 1))
    assert validate_serial(serial) is True


def test_brd_10_rejects_three_character_product_code():
    import pytest

    with pytest.raises(ValueError):
        list(generate_serials("BAT", 1))


def test_brd_10_rejects_five_character_product_code():
    import pytest

    with pytest.raises(ValueError):
        list(generate_serials("STEEL", 1))


def test_brd_10_rejects_invalid_length_serial():
    assert validate_serial("BAT-20261205-000001-9") is False


def test_brd_10_rejects_non_alphanumeric_product_code():
    import pytest

    with pytest.raises(ValueError):
        list(generate_serials("BA!T", 1))
