import pytest

from traceability.lots.merge import merge_lots


def test_t04_merge_same_item_and_supplier():
    lot_a = {"lot_id": "LOT-010", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 30.0, "status": "available"}
    lot_b = {"lot_id": "LOT-011", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 45.0, "status": "available"}

    merged, links = merge_lots([lot_a, lot_b], "LOT-012")
    assert merged["lot_id"] == "LOT-012"
    assert merged["qty"] == 75.0
    assert lot_a["status"] == "consumed"
    assert lot_b["status"] == "consumed"
    assert len(links) == 2


@pytest.mark.parametrize(
    ("item_b", "supplier_b"),
    [
        ("COPPER-02", "SUP-A"),
        ("STEEL-01", "SUP-B"),
    ],
)
def test_t04_reject_mismatched_merge(item_b, supplier_b):
    lot_a = {"lot_id": "LOT-010", "item_id": "STEEL-01", "supplier_id": "SUP-A", "qty": 30.0, "status": "available"}
    lot_b = {"lot_id": "LOT-011", "item_id": item_b, "supplier_id": supplier_b, "qty": 45.0, "status": "available"}

    with pytest.raises(ValueError, match="same item and supplier"):
        merge_lots([lot_a, lot_b], "LOT-012")