"""Operations for splitting and merging material lots (F-04, R-01, R-02)."""

from datetime import datetime
from math import isclose
from typing import Optional

from traceability.ids import new_uuid, normalize_uuid
from traceability.lots.lot import Lot
from traceability.trace.genealogy_link import GenealogyLink


def _resolve_link_ids(count: int, link_ids: Optional[list[str]]) -> list[str]:
    if link_ids is None:
        return [new_uuid() for _ in range(count)]
    if len(link_ids) != count:
        raise ValueError(f"Expected {count} link_ids, got {len(link_ids)}")
    return [normalize_uuid(lid, "link_id") for lid in link_ids]


def split_lot(parent_lot: Lot, child_lots: list[Lot]) -> list[Lot]:
    """Validate and execute a lot split, consuming the parent lot (R-01, R-02)."""
    if parent_lot.status.lower() == "hold":
        raise ValueError(f"Parent lot {parent_lot.lot_id} is on hold and cannot be split")

    if parent_lot.status.lower() == "consumed" or parent_lot.quantity <= 0:
        raise ValueError(f"Parent lot {parent_lot.lot_id} has no available quantity to split")

    if not child_lots:
        raise ValueError("At least one child lot is required")

    child_ids = [lot.lot_id for lot in child_lots]
    if len(child_ids) != len(set(child_ids)):
        raise ValueError("Child lot IDs must be unique")

    if parent_lot.lot_id in child_ids:
        raise ValueError("Child lot IDs must differ from parent lot ID")

    for child in child_lots:
        if child.quantity <= 0:
            raise ValueError("Child lot quantity must be positive")
        if child.item_id != parent_lot.item_id:
            raise ValueError("Parent and child lots must have the same item ID")
        if child.unit != parent_lot.unit:
            raise ValueError("Parent and child lots must use the same unit")

    total_child_quantity = sum(lot.quantity for lot in child_lots)
    if not isclose(total_child_quantity, parent_lot.quantity, rel_tol=0, abs_tol=1e-9):
        raise ValueError("Child quantities must equal parent quantity")

    parent_lot.quantity = 0
    parent_lot.status = "consumed"
    return child_lots


def merge_lots(parent_lots: list[Lot], merged_lot: Lot) -> Lot:
    """Validate and execute a lot merge, consuming all parent lots (F-04, R-01, R-02)."""
    if len(parent_lots) < 2:
        raise ValueError("At least two parent lots are required")

    parent_ids = [lot.lot_id for lot in parent_lots]
    if len(parent_ids) != len(set(parent_ids)):
        raise ValueError("Parent lot IDs must be unique")

    if merged_lot.lot_id in parent_ids:
        raise ValueError("Merged lot ID must differ from parent lot IDs")

    for parent in parent_lots:
        if parent.status.lower() == "hold":
            raise ValueError(f"Parent lot {parent.lot_id} is on hold and cannot be merged")
        if parent.status.lower() == "consumed" or parent.quantity <= 0:
            raise ValueError("Parent lot quantity must be positive")
        if parent.item_id != merged_lot.item_id:
            raise ValueError("All lots must have the same item ID")
        if parent.unit != merged_lot.unit:
            raise ValueError("All lots must use the same unit")
        if parent.supplier_id != merged_lot.supplier_id:
            raise ValueError("All merged lots must belong to the same supplier")

    total_parent_quantity = sum(lot.quantity for lot in parent_lots)
    if not isclose(total_parent_quantity, merged_lot.quantity, rel_tol=0, abs_tol=1e-9):
        raise ValueError("Merged quantity must equal total parent quantity")

    for parent in parent_lots:
        parent.quantity = 0
        parent.status = "consumed"
    return merged_lot


def create_split_genealogy_links(
    parent_lot: Lot,
    child_lots: list[Lot],
    created_at: datetime,
    link_ids: Optional[list[str]] = None,
) -> list[GenealogyLink]:
    """Create SPLIT genealogy links from a parent lot to its child lots."""
    if not isinstance(created_at, datetime):
        raise TypeError("created_at must be a datetime object")

    resolved_ids = _resolve_link_ids(len(child_lots), link_ids)
    split_lot(parent_lot, child_lots)

    return [
        GenealogyLink(
            link_id=link_id,
            link_type="SPLIT",
            parent_lot_id=parent_lot.lot_id,
            child_lot_id=child.lot_id,
            po_id=None,
            operation_seq=None,
            serial_no=None,
            qty=child.quantity,
            created_at=created_at,
        )
        for link_id, child in zip(resolved_ids, child_lots)
    ]


def create_merge_genealogy_links(
    parent_lots: list[Lot],
    merged_lot: Lot,
    created_at: datetime,
    link_ids: Optional[list[str]] = None,
) -> list[GenealogyLink]:
    """Create MERGE genealogy links from parent lots to a merged output lot."""
    if not isinstance(created_at, datetime):
        raise TypeError("created_at must be a datetime object")

    resolved_ids = _resolve_link_ids(len(parent_lots), link_ids)
    parent_quantities = [parent.quantity for parent in parent_lots]
    merge_lots(parent_lots, merged_lot)

    return [
        GenealogyLink(
            link_id=link_id,
            link_type="MERGE",
            parent_lot_id=parent.lot_id,
            child_lot_id=merged_lot.lot_id,
            po_id=None,
            operation_seq=None,
            serial_no=None,
            qty=qty,
            created_at=created_at,
        )
        for link_id, parent, qty in zip(resolved_ids, parent_lots, parent_quantities)
    ]