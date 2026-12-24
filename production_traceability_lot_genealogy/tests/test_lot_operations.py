from datetime import datetime
import pytest

from traceability.lots.lot import Lot
from traceability.lots.lot_operations import (
    create_merge_genealogy_links,
    create_split_genealogy_links,
    merge_lots,
    split_lot,
)
from traceability.trace.backward import backward_trace
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLink


def _lot_uuid(n: int) -> str:
    return f"10000000-0000-4000-8000-{n:012d}"


def _link_uuid(n: int) -> str:
    return f"20000000-0000-4000-8000-{n:012d}"


def create_lot(num: int, quantity: float) -> Lot:
    return Lot(
        lot_id=_lot_uuid(num),
        item_id="ITEM-101",
        lot_number=f"LOT-{num}",
        quantity=quantity,
        unit="kg",
        status="available",
        supplier_id="SUP-10",
        supplier_lot_no=None,
        received_at=datetime(2026, 12, 3, 10, 0),
    )


def test_valid_lot_split():
    parent = create_lot(101, 100)
    children = [create_lot(102, 60), create_lot(103, 40)]

    result = split_lot(parent, children)

    assert len(result) == 2
    assert sum(lot.quantity for lot in result) == 100
    assert parent.quantity == 0
    assert parent.status == "consumed"


def test_invalid_lot_split_quantity():
    parent = create_lot(101, 100)
    children = [create_lot(102, 60), create_lot(103, 30)]

    with pytest.raises(ValueError):
        split_lot(parent, children)


def test_valid_lot_merge():
    parents = [create_lot(101, 60), create_lot(102, 40)]
    merged = create_lot(103, 100)

    result = merge_lots(parents, merged)

    assert result.lot_id == _lot_uuid(103)
    assert result.quantity == 100


def test_invalid_lot_merge_quantity():
    parents = [create_lot(101, 60), create_lot(102, 40)]
    merged = create_lot(103, 90)

    with pytest.raises(ValueError):
        merge_lots(parents, merged)


def test_split_creates_genealogy_links():
    parent = create_lot(101, 100)
    children = [create_lot(102, 60), create_lot(103, 40)]
    now = datetime(2026, 12, 3, 11, 0)

    links = create_split_genealogy_links(
        parent_lot=parent,
        child_lots=children,
        created_at=now,
        link_ids=[_link_uuid(10), _link_uuid(11)],
    )

    assert len(links) == 2
    assert links[0].link_id == _link_uuid(10)
    assert links[0].link_type == "SPLIT"
    assert links[0].parent_lot_id == _lot_uuid(101)
    assert links[0].child_lot_id == _lot_uuid(102)
    assert links[0].qty == 60

    assert links[1].link_id == _link_uuid(11)
    assert links[1].link_type == "SPLIT"
    assert links[1].parent_lot_id == _lot_uuid(101)
    assert links[1].child_lot_id == _lot_uuid(103)
    assert links[1].qty == 40


def test_merge_creates_genealogy_links():
    parents = [create_lot(101, 60), create_lot(102, 40)]
    merged = create_lot(103, 100)
    now = datetime(2026, 12, 3, 11, 30)

    links = create_merge_genealogy_links(
        parent_lots=parents,
        merged_lot=merged,
        created_at=now,
        link_ids=[_link_uuid(20), _link_uuid(21)],
    )

    assert len(links) == 2
    assert links[0].link_id == _link_uuid(20)
    assert links[0].link_type == "MERGE"
    assert links[0].parent_lot_id == _lot_uuid(101)
    assert links[0].child_lot_id == _lot_uuid(103)
    assert links[0].qty == 60

    assert links[1].link_id == _link_uuid(21)
    assert links[1].link_type == "MERGE"
    assert links[1].parent_lot_id == _lot_uuid(102)
    assert links[1].child_lot_id == _lot_uuid(103)
    assert links[1].qty == 40


def test_forward_trace_follows_lot_split():
    now = datetime(2026, 12, 3, 12, 0)
    l101, l102, l103 = _lot_uuid(101), _lot_uuid(102), _lot_uuid(103)

    links = [
        GenealogyLink(_link_uuid(1), "SPLIT", l101, l102, None, None, None, 60, now),
        GenealogyLink(_link_uuid(2), "SPLIT", l101, l103, None, None, None, 40, now),
    ]

    result = forward_trace(l101, links)
    assert set(result["lots"]) == {l101, l102, l103}


def test_backward_trace_follows_lot_split():
    now = datetime(2026, 12, 3, 12, 0)
    l101, l102, l103 = _lot_uuid(101), _lot_uuid(102), _lot_uuid(103)

    links = [
        GenealogyLink(_link_uuid(1), "SPLIT", l101, l102, None, None, None, 60, now),
        GenealogyLink(_link_uuid(2), "SPLIT", l101, l103, None, None, None, 40, now),
    ]

    result = backward_trace(l103, links)
    assert result["lots"] == [l101]


def test_forward_trace_follows_lot_merge():
    now = datetime(2026, 12, 3, 12, 0)
    l101, l102, l103 = _lot_uuid(101), _lot_uuid(102), _lot_uuid(103)

    links = [
        GenealogyLink(_link_uuid(1), "MERGE", l101, l103, None, None, None, 60, now),
        GenealogyLink(_link_uuid(2), "MERGE", l102, l103, None, None, None, 40, now),
    ]

    result = forward_trace(l101, links)
    assert set(result["lots"]) == {l101, l103}


def test_backward_trace_follows_lot_merge():
    now = datetime(2026, 12, 3, 12, 0)
    l101, l102, l103 = _lot_uuid(101), _lot_uuid(102), _lot_uuid(103)

    links = [
        GenealogyLink(_link_uuid(1), "MERGE", l101, l103, None, None, None, 60, now),
        GenealogyLink(_link_uuid(2), "MERGE", l102, l103, None, None, None, 40, now),
    ]

    result = backward_trace(l103, links)
    assert set(result["lots"]) == {l101, l102}