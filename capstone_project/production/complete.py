from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from lots.lot import Lot
from production.orders import ProductionOrder
from trace.geneaology import GenealogyLink


def complete_production(
    session: Session,
    production_order: int,
    finished_lot_number: str,
    finished_item_id: str,
    quantity_good,
    unit: str
):
    """
    Complete a production order and create a finished lot.
    The caller is responsible for committing or rolling back.
    """

    # Find production order
    order = session.get(ProductionOrder, production_order)

    if order is None:
        raise LookupError("Production order not found")

    # Validate quantity
    try:
        quantity_good = Decimal(str(quantity_good))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid production quantity")

    if not quantity_good.is_finite() or quantity_good <= 0:
        raise ValueError("Production quantity must be positive")

    # Prevent completing the same order twice
    if order.finished_at is not None:
        raise ValueError("Production order is already completed")

    # Validate required fields
    if not finished_lot_number or not finished_lot_number.strip():
        raise ValueError("Finished lot number is required")

    if not finished_item_id:
        raise ValueError("Finished item ID is required")

    if not unit or not unit.strip():
        raise ValueError("Unit is required")

    # Check planned quantity
    if quantity_good > Decimal(str(order.qty_planned)):
        raise ValueError("Good quantity exceeds planned quantity")

    # Prevent duplicate lot numbers
    existing_lot = session.execute(
        select(Lot).where(
            Lot.lot_number == finished_lot_number
        )
    ).scalar_one_or_none()

    if existing_lot is not None:
        raise ValueError("Finished lot number already exists")

    # Create finished lot
    completed_at = datetime.now(timezone.utc)

    finished_lot = Lot(
        item_id=finished_item_id,
        lot_number=finished_lot_number,
        quantity=quantity_good,
        unit=unit,
        received_at=completed_at,
        status="available"
    )

    session.add(finished_lot)
    session.flush()

    # Update production order
    order.qty_good = quantity_good
    order.finished_at = completed_at

    # Record production genealogy
    output_link = GenealogyLink(
        link_type="produce",
        parent_lot_id=None,
        child_lot_id=finished_lot.lot_id,
        po_id=order.po_id,
        operation_seq=None,
        serial_no=None,
        qty=quantity_good,
        created_at=completed_at
    )

    session.add(output_link)
    session.flush()

    return finished_lot