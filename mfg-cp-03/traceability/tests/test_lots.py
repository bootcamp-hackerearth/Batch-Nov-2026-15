from decimal import Decimal

import pytest

from traceability.errors import NotFoundError, ValidationError
from traceability.lots.lot import create_lot, find_lots_by_number, get_lot
from traceability.models import LotStatus


def test_create_lot_stores_all_fields(store):
    lot = create_lot(store, item_id=" COMP-1 ", lot_number="L1", quantity="12.5", unit="kg",
                     supplier_id="SUP-1", supplier_lot_no="X9")
    assert (lot.item_id, lot.lot_number, lot.quantity, lot.unit) == ("COMP-1", "L1", Decimal("12.5"), "kg")
    assert lot.status is LotStatus.AVAILABLE and lot.received_at is not None
    assert get_lot(store, lot.lot_id) is lot


def test_r03_duplicate_number_same_item_and_supplier_is_422(b):
    b.lot("L1")
    with pytest.raises(ValidationError) as e:
        b.lot("L1")
    assert e.value.http_status == 422


def test_r03_same_number_allowed_for_other_supplier_or_item(b):
    b.lot("L1")
    b.lot("L1", supplier="SUP-2")
    b.lot("L1", item="COMP-2")


def test_internal_lot_without_supplier(store):
    a = create_lot(store, item_id="X", lot_number="INT-1", quantity=1, unit="pcs")
    assert a.supplier_id is None
    with pytest.raises(ValidationError):
        create_lot(store, item_id="X", lot_number="INT-1", quantity=1, unit="pcs")


@pytest.mark.parametrize("kw", [{"quantity": 0}, {"quantity": -3}, {"lot_number": ""},
                                {"item_id": None}, {"unit": " "}])
def test_create_lot_validation(store, kw):
    args = dict(item_id="X", lot_number="L", quantity=1, unit="kg") | kw
    with pytest.raises(ValidationError):
        create_lot(store, **args)


def test_find_by_number_and_unknown_lot(b, store):
    lot = b.lot("L7")
    assert find_lots_by_number(store, "L7") == [lot]
    assert find_lots_by_number(store, "nope") == []
    with pytest.raises(NotFoundError):
        get_lot(store, "missing")
