import pytest
from datetime import datetime
from traceability.trace.genealogy_link import GenealogyLink
from traceability.lots.lot import Lot
from traceability.lots.lot_operations import split_lot, merge_lots
from traceability.lots.lot_operations import (
    create_split_genealogy_links,
    create_merge_genealogy_links,
)
from traceability.trace.forward import forward_trace
from traceability.trace.backward import backward_trace


def create_lot(lot_id, quantity):
    return Lot(
        lot_id=lot_id,
        item_id=101,
        lot_number=f"LOT-{lot_id}",
        quantity=quantity,
        unit="kg",
        status="available",
        supplier_id=10,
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

    assert result.lot_id == 103
    assert result.quantity == 100


def test_invalid_lot_merge_quantity():
    parents = [create_lot(101, 60), create_lot(102, 40)]
    merged = create_lot(103, 90)

    with pytest.raises(ValueError):
        merge_lots(parents, merged)


def test_split_creates_genealogy_links():
    parent = create_lot(101, 100)
    children = [
        create_lot(102, 60),
        create_lot(103, 40),
    ]

    now = datetime(2026, 12, 3, 11, 0)

    links = create_split_genealogy_links(
        parent_lot=parent,
        child_lots=children,
        first_link_id=10,
        created_at=now,
    )

    assert len(links) == 2

    assert links[0].link_type == "SPLIT"
    assert links[0].parent_lot_id == 101
    assert links[0].child_lot_id == 102
    assert links[0].qty == 60

    assert links[1].link_type == "SPLIT"
    assert links[1].parent_lot_id == 101
    assert links[1].child_lot_id == 103
    assert links[1].qty == 40


def test_merge_creates_genealogy_links():
    parents = [
        create_lot(101, 60),
        create_lot(102, 40),
    ]
    merged = create_lot(103, 100)

    now = datetime(2026, 12, 3, 11, 30)

    links = create_merge_genealogy_links(
        parent_lots=parents,
        merged_lot=merged,
        first_link_id=20,
        created_at=now,
    )

    assert len(links) == 2

    assert links[0].link_type == "MERGE"
    assert links[0].parent_lot_id == 101
    assert links[0].child_lot_id == 103
    assert links[0].qty == 60

    assert links[1].link_type == "MERGE"
    assert links[1].parent_lot_id == 102
    assert links[1].child_lot_id == 103
    assert links[1].qty == 40


def test_forward_trace_follows_lot_split():
    now = datetime(2026, 12, 3, 12, 0)

    links = [
        GenealogyLink(
            link_id=1,
            link_type="SPLIT",
            parent_lot_id=101,
            child_lot_id=102,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=60,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="SPLIT",
            parent_lot_id=101,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=40,
            created_at=now,
        ),
    ]

    result = forward_trace(101, links)

    assert set(result["lots"]) == {101, 102, 103}


def test_backward_trace_follows_lot_split():
    now = datetime(2026, 12, 3, 12, 0)

    links = [
        GenealogyLink(
            link_id=1,
            link_type="SPLIT",
            parent_lot_id=101,
            child_lot_id=102,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=60,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="SPLIT",
            parent_lot_id=101,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=40,
            created_at=now,
        ),
    ]

    result = backward_trace(103, links)

    assert result["lots"] == [101]


def test_forward_trace_follows_lot_merge():
    now = datetime(2026, 12, 3, 12, 0)

    links = [
        GenealogyLink(
            link_id=1,
            link_type="MERGE",
            parent_lot_id=101,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=60,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="MERGE",
            parent_lot_id=102,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=40,
            created_at=now,
        ),
    ]

    result = forward_trace(101, links)

    assert set(result["lots"]) == {101, 103}


def test_backward_trace_follows_lot_merge():
    now = datetime(2026, 12, 3, 12, 0)

    links = [
        GenealogyLink(
            link_id=1,
            link_type="MERGE",
            parent_lot_id=101,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=60,
            created_at=now,
        ),
        GenealogyLink(
            link_id=2,
            link_type="MERGE",
            parent_lot_id=102,
            child_lot_id=103,
            po_id=None,
            operation_seq=0,
            serial_no=None,
            qty=40,
            created_at=now,
        ),
    ]

    result = backward_trace(103, links)

    assert set(result["lots"]) == {101, 102}

