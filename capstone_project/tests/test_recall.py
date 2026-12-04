from types import SimpleNamespace
from decimal import Decimal

from trace.recall import recall_scope


genealogy_links = [
    SimpleNamespace(
        parent_lot_id=100,
        child_lot_id=None,
        serial_no="S1",
        po_id=501
    ),
    SimpleNamespace(
        parent_lot_id=100,
        child_lot_id=None,
        serial_no="S2",
        po_id=501
    )
]

shipment_lines = [
    SimpleNamespace(
        ship_id=201,
        serial_no="S1",
        lot_id=None,
        qty=Decimal("1")
    ),
    SimpleNamespace(
        ship_id=202,
        serial_no="S2",
        lot_id=None,
        qty=Decimal("1")
    )
]

lots = [
    SimpleNamespace(
        lot_id=100,
        quantity=Decimal("50"),
        status="available"
    )
]

serials = [
    SimpleNamespace(serial_no="S1", po_id=501),
    SimpleNamespace(serial_no="S2", po_id=501)
]

shipments = [
    SimpleNamespace(ship_id=201, customer_id=301),
    SimpleNamespace(ship_id=202, customer_id=302)
]

result = recall_scope(
    start_lot_id=100,
    genealogy_links=genealogy_links,
    shipment_lines=shipment_lines,
    lots=lots,
    serials=serials,
    shipments=shipments
)

print(result)

assert result["lot_id"] == 100
assert result["serials"] == {"S1", "S2"}
assert result["shipments"] == {201, 202}
assert result["customer_ids"] == {301, 302}
assert result["in_stock_qty"] == Decimal("50")

print("All recall tests passed!")