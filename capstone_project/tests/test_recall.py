from types import SimpleNamespace
from decimal import Decimal
from trace.recall import recall_scope

# Genealogy: Lot 100 produces Serial S1 and Serial S2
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

# Shipment records
shipment_lines = [
    SimpleNamespace(ship_id=201, serial_no="S1", lot_id=None),
    SimpleNamespace(ship_id=202, serial_no="S2", lot_id=None)
]

# Lot inventory
lots = [
    SimpleNamespace(
        lot_id=100,
        quantity=Decimal("50"),
        status="available"
    )
]

result = recall_scope(
    start_lot_id=100,
    genealogy_links=genealogy_links,
    shipment_lines=shipment_lines,
    lots=lots
)

print(result)