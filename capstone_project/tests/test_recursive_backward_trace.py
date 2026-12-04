from types import SimpleNamespace
from trace.backward import backward_trace


def test_recursive_backward_trace():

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

    serials = [
        SimpleNamespace(
            serial_no="S1",
            po_id=502
        )
    ]

    result = backward_trace(
        start_node_type="serial",
        start_node_id="S1",
        genealogy_links=genealogy_links,
        serials=serials
    )

    print(result)

    assert 100 in result["lot_ids"]
    assert 200 in result["lot_ids"]

    assert 501 in result["production_order_ids"]
    assert 502 in result["production_order_ids"]