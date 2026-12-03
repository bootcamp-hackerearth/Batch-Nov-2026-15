
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from lots.lot import Lot
from trace.geneaology import GenealogyLink


def split_lot(
    session: Session,
    lot_id: UUID,
    parts: list
):
    """
    Split one parent lot into multiple child lots.

    The sum of child quantities must exactly equal
    the original parent lot quantity.

    The caller manages commit and rollback.
    """

    # 1. Validate number of child lots
    if not isinstance(parts, list) or len(parts) < 2:
        raise ValueError("A split requires at least two child lots")

    # 2. Find and lock parent lot
    parent = session.execute(
        select(Lot)
        .where(Lot.lot_id == lot_id)
        .with_for_update()
    ).scalar_one_or_none()

    if parent is None:
        raise LookupError("Parent lot not found")

    # 3. Check parent status
    if parent.status == "hold":
        raise PermissionError("Cannot split a lot on hold")

    if parent.status not in ("available", "released"):
        raise ValueError("Lot is not available for splitting")

    # 4. Convert quantities to Decimal
    try:
        quantities = [Decimal(str(q)) for q in parts]
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid child lot quantity")

    if any(not q.is_finite() or q <= 0 for q in quantities):
        raise ValueError("Child quantities must be positive")

    # 5. Check exact quantity conservation
    parent_quantity = Decimal(str(parent.quantity))
    total_quantity = sum(quantities, Decimal("0"))

    if total_quantity != parent_quantity:
        raise ValueError(
            f"Child quantities must equal parent quantity "
            f"({parent_quantity}). Received {total_quantity}"
        )

    # 6. Create child lots and genealogy links
    children = []
    split_time = datetime.now(timezone.utc)

    for index, quantity in enumerate(quantities, start=1):

        child = Lot(
            item_id=parent.item_id,
            lot_number=f"{parent.lot_number}-S{index:02d}",
            quantity=quantity,
            unit=parent.unit,
            received_at=split_time,
            supplier_id=parent.supplier_id,
            supplier_lot_no=parent.supplier_lot_no,
            status="available"
        )

        session.add(child)
        session.flush()

        link = GenealogyLink(
            link_type="split",
            parent_lot_id=parent.lot_id,
            child_lot_id=child.lot_id,
            po_id=None,
            operation_seq=None,
            serial_no=None,
            qty=quantity,
            created_at=split_time
        )

        session.add(link)
        children.append(child)

    # 7. Mark original parent as consumed
    parent.quantity = Decimal("0.000")
    parent.status = "consumed"

    session.flush()

    return children
