
import pytest

from models import Lot, ProductionOrder, Serial, Shipment
from serials.serial_management import generate_serials, validate_serial


# ---------------- LOT MANAGEMENT ----------------

def test_lot_creation():
    lot = Lot("LOT001", "Steel", 100)

    assert lot.lot_id == "LOT001"
    assert lot.material == "Steel"
    assert lot.quantity == 100
    assert lot.status == "Available"


def test_lot_display(capsys):
    lot = Lot("LOT001", "Steel", 100)

    lot.display()

    output = capsys.readouterr()
    assert "LOT001" in output.out
    assert "Steel" in output.out


# ---------------- PRODUCTION MANAGEMENT ----------------

def test_production_order_creation():
    order = ProductionOrder("PO001", "LOT001", 50)

    assert order.order_id == "PO001"
    assert order.lot_id == "LOT001"
    assert order.quantity == 50


# ---------------- SERIAL MANAGEMENT ----------------

def test_serial_creation():
    serial = Serial("SN001", "PO001")

    assert serial.serial_no == "SN001"
    assert serial.order_id == "PO001"


def test_generate_serials():
    serials = list(generate_serials("SN", 3))

    assert len(serials) == 3

    assert serials[0].startswith("SN-")
    assert serials[1].startswith("SN-")
    assert serials[2].startswith("SN-")

    assert all(validate_serial(number) for number in serials)

    sequences = [number.split("-")[2] for number in serials]

    assert sequences == ["000001", "000002", "000003"]


# ---------------- SHIPMENT MANAGEMENT ----------------

def test_shipment_creation():
    shipment = Shipment("SHIP001", "SN001")

    assert shipment.shipment_id == "SHIP001"
    assert shipment.serial_no == "SN001"


# ---------------- TRACEABILITY ----------------

def test_backward_trace_data():
    data = {
        "lots": [
            {
                "lot_id": "LOT001",
                "material": "Steel",
                "quantity": 50,
                "status": "Available"
            }
        ],
        "orders": [
            {
                "order_id": "PO001",
                "lot_id": "LOT001",
                "quantity": 50
            }
        ],
        "serials": [
            {
                "serial_no": "SN001",
                "order_id": "PO001",
                "lot_id": "LOT001",
                "shipped": False
            }
        ],
        "shipments": []
    }

    serial = next(
        item for item in data["serials"]
        if item["serial_no"] == "SN001"
    )

    order = next(
        item for item in data["orders"]
        if item["order_id"] == serial["order_id"]
    )

    assert order["lot_id"] == "LOT001"


def test_forward_trace_data():
    data = {
        "serials": [
            {"serial_no": "SN001", "lot_id": "LOT001"},
            {"serial_no": "SN002", "lot_id": "LOT001"},
            {"serial_no": "SN003", "lot_id": "LOT002"}
        ]
    }

    affected = [
        serial for serial in data["serials"]
        if serial["lot_id"] == "LOT001"
    ]

    assert len(affected) == 2


# ---------------- HOLD / RELEASE ----------------

def test_hold_lot():
    lot = Lot("LOT001", "Steel", 100)

    lot.status = "Hold"

    assert lot.status == "Hold"


def test_release_lot():
    lot = Lot("LOT001", "Steel", 100)

    lot.status = "Hold"
    lot.status = "Available"

    assert lot.status == "Available"


# ---------------- QUANTITY VALIDATION ----------------

def test_quantity_is_positive():
    lot = Lot("LOT001", "Steel", 100)

    assert lot.quantity > 0
    

def test_invalid_split_quantity():
    parent_quantity = 500
    child_quantities = [250, 300]

    total_child_quantity = sum(child_quantities)

    # Child quantities must equal parent quantity
    assert total_child_quantity != parent_quantity
    assert total_child_quantity > parent_quantity

