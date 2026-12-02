from types import SimpleNamespace

from traceability.trace.backward_trace import backward_trace


def test_backward_trace():

    # Sample genealogy relationships

    genealogy_links = [

        SimpleNamespace(
            child_lot_id=None,
            serial_no="F-02-0001",
            parent_lot_id="LOT-003",
            po_id="PO-102"
        ),

        SimpleNamespace(
            child_lot_id="LOT-003",
            serial_no=None,
            parent_lot_id="LOT-002",
            po_id="PO-102"
        ),

        SimpleNamespace(
            child_lot_id="LOT-002",
            serial_no=None,
            parent_lot_id="LOT-001",
            po_id="PO-101"
        )
    ]

    result = backward_trace(
        "F-02-0001",
        genealogy_links
    )

    assert result["lots"] == {
        "LOT-001",
        "LOT-002",
        "LOT-003"
    }

    assert result["production_orders"] == {
        "PO-101",
        "PO-102"
    }