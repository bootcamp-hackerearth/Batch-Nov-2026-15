
"""Operations for splitting and merging material lots."""

from math import isclose
from datetime import datetime
from traceability.trace.genealogy_link import GenealogyLink
from traceability.lots.lot import Lot


def split_lot(parent_lot: Lot, child_lots: list[Lot]) -> list[Lot]:
    """Validate that child lots account for the entire parent quantity."""

    if not child_lots:
        raise ValueError("At least one child lot is required")

    child_ids = [lot.lot_id for lot in child_lots]

    if len(child_ids) != len(set(child_ids)):
        raise ValueError("Child lot IDs must be unique")

    if parent_lot.lot_id in child_ids:
        raise ValueError("Child lot IDs must differ from parent lot ID")

    for child in child_lots:
        if child.item_id != parent_lot.item_id:
            raise ValueError("Parent and child lots must have the same item ID")

        if child.unit != parent_lot.unit:
            raise ValueError("Parent and child lots must use the same unit")

    total_child_quantity = sum(lot.quantity for lot in child_lots)

    if not isclose(
        total_child_quantity,
        parent_lot.quantity,
        rel_tol=0,
        abs_tol=1e-9,
    ):
        raise ValueError("Child quantities must equal parent quantity")

    return child_lots


def merge_lots(parent_lots: list[Lot], merged_lot: Lot) -> Lot:
    """Validate that a merged lot accounts for all parent quantities."""

    if len(parent_lots) < 2:
        raise ValueError("At least two parent lots are required")

    parent_ids = [lot.lot_id for lot in parent_lots]

    if len(parent_ids) != len(set(parent_ids)):
        raise ValueError("Parent lot IDs must be unique")

    if merged_lot.lot_id in parent_ids:
        raise ValueError("Merged lot ID must differ from parent lot IDs")

    for parent in parent_lots:
        if parent.item_id != merged_lot.item_id:
            raise ValueError("All lots must have the same item ID")

        if parent.unit != merged_lot.unit:
            raise ValueError("All lots must use the same unit")

    total_parent_quantity = sum(lot.quantity for lot in parent_lots)

    if not isclose(
        total_parent_quantity,
        merged_lot.quantity,
        rel_tol=0,
        abs_tol=1e-9,
    ):
        raise ValueError("Merged quantity must equal total parent quantity")

    return merged_lot


def create_split_genealogy_links(
    parent_lot: Lot,
    child_lots: list[Lot],
    first_link_id: int,
    created_at: datetime,
) -> list[GenealogyLink]:
    """Create genealogy links from a parent lot to its split child lots."""

    split_lot(parent_lot, child_lots)

    if first_link_id <= 0:
        raise ValueError("First link ID must be positive")

    if not isinstance(created_at, datetime):
        raise TypeError("created_at must be a datetime object")

    links = []

    for index, child in enumerate(child_lots):
        links.append(
            GenealogyLink(
                link_id=first_link_id + index,
                link_type="SPLIT",
                parent_lot_id=parent_lot.lot_id,
                child_lot_id=child.lot_id,
                po_id=None,
                operation_seq=0,
                serial_no=None,
                qty=child.quantity,
                created_at=created_at,
            )
        )

    return links


def create_merge_genealogy_links(
    parent_lots: list[Lot],
    merged_lot: Lot,
    first_link_id: int,
    created_at: datetime,
) -> list[GenealogyLink]:
    """Create genealogy links from parent lots to a merged output lot."""

    merge_lots(parent_lots, merged_lot)

    if first_link_id <= 0:
        raise ValueError("First link ID must be positive")

    if not isinstance(created_at, datetime):
        raise TypeError("created_at must be a datetime object")

    links = []

    for index, parent in enumerate(parent_lots):
        links.append(
            GenealogyLink(
                link_id=first_link_id + index,
                link_type="MERGE",
                parent_lot_id=parent.lot_id,
                child_lot_id=merged_lot.lot_id,
                po_id=None,
                operation_seq=0,
                serial_no=None,
                qty=parent.quantity,
                created_at=created_at,
            )
        )

    return links

