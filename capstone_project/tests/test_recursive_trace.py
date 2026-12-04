from types import SimpleNamespace
from trace.forward import forward_trace


def test_recursive_forward_trace():

    genealogy_links = [
        # PO1: Lot A is consumed
        SimpleNamespace(
            parent_lot_id=100,
            child_lot_id=None,
            serial_no=None,
            po_id=501,
            link_type="consume"
        ),

        # PO1: Lot B is produced
        SimpleNamespace(
            parent_lot_id=None,
            child_lot_id=200,
            serial_no=None,
            po_id=501,
            link_type="produce"
        ),

        # PO2: Lot B is consumed
        SimpleNamespace(
            parent_lot_id=200,
            child_lot_id=None,
            serial_no=None,
            po_id=502,
            link_type="consume"
        ),

        # PO2: Serial S1 is produced
        SimpleNamespace(
            parent_lot_id=None,
            child_lot_id=None,
            serial_no="S1",
            po_id=502,
            link_type="produce"
        )
    ]

    shipment_lines = [
        SimpleNamespace(
            ship_id=301,
            serial_no="S1",
            lot_id=None
        )
    ]

    result = forward_trace(
        start_lot_id=100,
        genealogy_links=genealogy_links,
        shipment_lines=shipment_lines
    )

    print(result)

    assert 100 in result["lot_ids"]
    assert 200 in result["lot_ids"]

    assert 501 in result["production_order_ids"]
    assert 502 in result["production_order_ids"]

    assert "S1" in result["serial_nos"]
    assert 301 in result["shipment_ids"]