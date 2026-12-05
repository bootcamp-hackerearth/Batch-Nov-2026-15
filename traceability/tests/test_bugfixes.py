import pytest
from traceability.errors import ValidationError
from traceability.lots.merge import merge_lots
from traceability.lots.split import split_lot
from traceability.production.orders import (
    complete_production_order,
    create_production_order,
    start_production_order,
)
from traceability.serials.serial import (
    calculate_check_digit,
    create_serial_record,
    is_valid_serial,
)
from traceability.shipments.ship import create_shipment
from traceability.trace.backward import trace_backward
from traceability.trace.forward import trace_forward
from traceability.trace.recall import generate_recall_report


# BUG-001: Duplicate shipment IDs must not overwrite history or double-deduct stock
def test_duplicate_shipment_id_rejected():
    lots_by_id = {"FIN-501": {"lot_id": "FIN-501", "qty": 50.0, "status": "available"}}
    shipments_by_id = {}

    create_shipment(shipments_by_id, lots_by_id, "SHIP-01", "CUST-ACME", "FIN-501", 20.0)

    with pytest.raises(ValueError, match="Duplicate Shipment"):
        create_shipment(shipments_by_id, lots_by_id, "SHIP-01", "CUST-BETA", "FIN-501", 10.0)

    assert lots_by_id["FIN-501"]["qty"] == 30.0
    assert shipments_by_id["SHIP-01"]["customer_id"] == "CUST-ACME"


# BUG-007: Merging lots must not overwrite an existing lot ID
def test_merge_rejects_existing_target_lot_id():
    lots_by_id = {
        "RAW-1": {"lot_id": "RAW-1", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 30.0, "status": "available"},
        "RAW-2": {"lot_id": "RAW-2", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 20.0, "status": "available"},
        "FIN-999": {"lot_id": "FIN-999", "item_id": "GEAR-X", "supplier_id": "INTERNAL", "qty": 100.0, "status": "available"},
    }

    with pytest.raises(ValueError, match="Duplicate Lot"):
        merge_lots([lots_by_id["RAW-1"], lots_by_id["RAW-2"]], "FIN-999", lots_by_id=lots_by_id)

    assert lots_by_id["FIN-999"]["item_id"] == "GEAR-X"
    assert lots_by_id["FIN-999"]["qty"] == 100.0
    assert lots_by_id["RAW-1"]["qty"] == 30.0
    assert lots_by_id["RAW-2"]["qty"] == 20.0


# BUG-002: Fractional splits (0.1 + 0.2 == 0.3) must pass with Decimal precision
def test_decimal_split_quantities_accepted():
    parent = {
        "lot_id": "LOT-DEC-1",
        "item_id": "STEEL-01",
        "supplier_id": "SUP-A",
        "qty": 0.3,
        "status": "available",
    }
    children, links = split_lot(parent, [0.1, 0.2])

    assert len(children) == 2
    assert children[0]["qty"] == 0.1
    assert children[1]["qty"] == 0.2
    assert len(links) == 2
    assert parent["qty"] == 0.0
    assert parent["status"] == "consumed"


# BUG-003: Impossible calendar dates must fail serial validation even with a valid check digit
def test_serial_rejects_impossible_calendar_dates():
    bad_date_prefix = "PROD-20261399-000001"
    bad_date_serial = f"{bad_date_prefix}-{calculate_check_digit(bad_date_prefix)}"
    assert is_valid_serial(bad_date_serial) is False

    non_leap_prefix = "PROD-20260229-000001"
    non_leap_serial = f"{non_leap_prefix}-{calculate_check_digit(non_leap_prefix)}"
    assert is_valid_serial(non_leap_serial) is False

    leap_prefix = "PROD-20240229-000001"
    leap_serial = f"{leap_prefix}-{calculate_check_digit(leap_prefix)}"
    assert is_valid_serial(leap_serial) is True


# BUG-006: Production orders must transition planned -> in_progress -> completed
def test_production_order_requires_in_progress_before_complete():
    orders_by_id = {}
    create_production_order(orders_by_id, "PO-101", "GEAR-X", 50.0)

    with pytest.raises(ValidationError, match="start it first"):
        complete_production_order(orders_by_id, "PO-101", 50.0)

    start_production_order(orders_by_id, "PO-101")
    completed = complete_production_order(orders_by_id, "PO-101", 48.0)

    assert completed["status"] == "completed"
    assert completed["qty_good"] == 48.0
    assert completed["started_at"] is not None
    assert completed["finished_at"] is not None


# BUG-005: Backward trace must resolve a finished serial number to its lot
def test_backward_trace_from_serial_number():
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    serials_by_id = {
        "PROD-20261202-000001-6": {"serial_no": "PROD-20261202-000001-6", "lot_id": "FIN-501"}
    }

    upstream = list(trace_backward("PROD-20261202-000001-6", links, serials_by_id=serials_by_id))
    assert [edge["parent_lot_id"] for edge in upstream] == ["LOT-001-S1", "LOT-001"]


# BUG-004: Trace and recall must enforce max_depth and timeout limits
def test_trace_enforces_depth_and_timeout_limits():
    links = [
        {"type": "split", "parent_lot_id": "LOT-1", "child_lot_id": "LOT-2", "qty": 50.0},
        {"type": "consume", "parent_lot_id": "LOT-2", "child_lot_id": "LOT-3", "qty": 50.0},
    ]

    with pytest.raises(ValueError, match="Depth Limit"):
        list(trace_forward("LOT-1", links, max_depth=1))

    with pytest.raises(ValueError, match="Depth Limit"):
        list(trace_backward("LOT-3", links, max_depth=1))

    with pytest.raises(ValueError, match="Depth Limit"):
        generate_recall_report("LOT-1", links, {}, max_depth=1)

    with pytest.raises(TimeoutError, match="Timeout"):
        list(trace_forward("LOT-1", links, timeout_seconds=-1.0))


# BUG-008: Serial creation must reject unknown finished lots, held lots, and duplicates
def test_serial_creation_rejects_unknown_lot_and_duplicates():
    lots_by_id = {
        "FIN-501": {"lot_id": "FIN-501", "item_id": "GEAR-X", "qty": 40.0, "status": "available"},
        "FIN-HOLD": {"lot_id": "FIN-HOLD", "item_id": "GEAR-X", "qty": 20.0, "status": "hold"},
    }
    serials_by_id = {}

    with pytest.raises(ValueError, match="Not Found"):
        create_serial_record(serials_by_id, lots_by_id, "ABC123", "TEST-20261204-000001")
    assert serials_by_id == {}

    with pytest.raises(ValueError, match="Hold Conflict"):
        create_serial_record(serials_by_id, lots_by_id, "FIN-HOLD", "GEARX-20261204-000001")
    assert serials_by_id == {}

    created = create_serial_record(serials_by_id, lots_by_id, "FIN-501", "GEARX-20261204-000001")
    assert created["serial_no"] == "GEARX-20261204-000001-8"

    with pytest.raises(ValueError, match="Duplicate Serial"):
        create_serial_record(serials_by_id, lots_by_id, "fin-501", "gearx-20261204-000001")

    assert len(serials_by_id) == 1
    assert lots_by_id["FIN-501"]["serial_numbers"] == ["GEARX-20261204-000001-8"]


# BUG-009: Merging consumed, zero-quantity, or identical source lots must be rejected
def test_merge_rejects_consumed_or_zero_qty_lots():
    lots_by_id = {
        "LOT-001": {"lot_id": "LOT-001", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 0.0, "status": "consumed"},
        "LOT-001-S2": {"lot_id": "LOT-001-S2", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 40.0, "status": "available"},
    }

    with pytest.raises(ValueError, match="consumed or zero-quantity"):
        merge_lots([lots_by_id["LOT-001"], lots_by_id["LOT-001-S2"]], "LOT-004", lots_by_id=lots_by_id)

    with pytest.raises(ValueError, match="distinct"):
        merge_lots([lots_by_id["LOT-001-S2"], lots_by_id["LOT-001-S2"]], "LOT-004", lots_by_id=lots_by_id)

    assert "LOT-004" not in lots_by_id
    assert lots_by_id["LOT-001-S2"]["qty"] == 40.0
    assert lots_by_id["LOT-001-S2"]["status"] == "available"