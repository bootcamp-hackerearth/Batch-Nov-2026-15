import uuid
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from lots.lot import Lot
from trace.geneaology import GenealogyLink


def merge_lots(
    session: Session,
    lot_ids: list[uuid.UUID],
    merged_lot_number: str | None = None
) -> Lot:
    """
    Merge two or more available lots into one new lot.

    The original lots are marked as consumed.
    The new lot receives the combined quantity.
    """

    # 1. Validate the input
    if not lot_ids or len(lot_ids) < 2:
        raise ValueError("At least two lot IDs are required for a merge.")

    if len(set(lot_ids)) != len(lot_ids):
        raise ValueError("Duplicate lot IDs are not allowed.")

    # 2. Fetch and lock the lots
    statement = (
        select(Lot)
        .where(Lot.lot_id.in_(lot_ids))
        .with_for_update()
    )

    lots = session.scalars(statement).all()

    if len(lots) != len(lot_ids):
        raise ValueError("One or more lots could not be found.")

    # 3. Check that all lots are available
    for lot in lots:
        if lot.status != "available":
            raise ValueError(
                f"Lot {lot.lot_number} is not available for merging."
            )

        if lot.quantity <= 0:
            raise ValueError(
                f"Lot {lot.lot_number} has no quantity available."
            )

    # 4. Check that all lots belong to the same item
    item_ids = {lot.item_id for lot in lots}

    if len(item_ids) != 1:
        raise ValueError("All lots must belong to the same item.")

    # 5. Check that all lots use the same unit
    units = {lot.unit for lot in lots}

    if len(units) != 1:
        raise ValueError("All lots must have the same unit.")

    # 6. Calculate the combined quantity
    total_quantity = sum(
        (Decimal(str(lot.quantity)) for lot in lots),
        Decimal("0")
    )

    if not total_quantity.is_finite() or total_quantity <= 0:
        raise ValueError("The combined quantity must be positive and finite.")

    # 7. Generate a lot number if one was not provided
    if merged_lot_number is None:
        merged_lot_number = f"MERGED-{uuid.uuid4().hex[:8].upper()}"

    if not merged_lot_number.strip():
        raise ValueError("Merged lot number cannot be empty.")

    # 8. Create the new merged lot
    now = datetime.now(timezone.utc)

    merged_lot = Lot(
        item_id=lots[0].item_id,
        lot_number=merged_lot_number,
        quantity=total_quantity,
        unit=lots[0].unit,
        received_at=now,
        supplier_id=None,
        supplier_lot_no=None,
        status="available"
    )

    session.add(merged_lot)
    session.flush()

    # 9. Record genealogy links and consume original lots
    for lot in lots:
        genealogy_link = GenealogyLink(
            link_type="merge",
            parent_lot_id=lot.lot_id,
            child_lot_id=merged_lot.lot_id,
            qty=lot.quantity,
            created_at=now
        )

        session.add(genealogy_link)

        lot.quantity = Decimal("0")
        lot.status = "consumed"

    session.flush()

    return merged_lot