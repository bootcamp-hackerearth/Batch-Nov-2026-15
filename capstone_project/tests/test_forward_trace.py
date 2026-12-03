
from types import SimpleNamespace
from trace.forward import forward_trace


# Lot A produces serials S1 and S2 through production order PO1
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

# S1 is shipped to customer C1; S2 to customer C2
shipment_lines = [
    SimpleNamespace(
        ship_id=201,
        serial_no="S1",
        lot_id=None
    ),
    SimpleNamespace(
        ship_id=202,
        serial_no="S2",
        lot_id=None
    )
]

result = forward_trace(
    start_lot_id=100,
    genealogy_links=genealogy_links,
    shipment_lines=shipment_lines
)

print(result)

assert result["lot_ids"] == {100}
assert result["serial_nos"] == {"S1", "S2"}
assert result["production_order_ids"] == {501}
assert result["shipment_ids"] == {201, 202}

print("All forward trace tests passed!")
