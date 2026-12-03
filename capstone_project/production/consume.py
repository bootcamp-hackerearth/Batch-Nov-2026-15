
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from lots.lot import Lot
from production.orders import ProductionOrder
from trace.geneaology import GenealogyLink


def consume_lot(
    session: Session,
    production_order: int,
    operation_seq: int,
    lot_id,
    qty_used
):
    """
    Record material consumption against a production order.

    Returns the created genealogy link.

    The caller is responsible for committing or rolling
    back the transaction.
    """

    # Validate quantity
    try:
        qty_used = Decimal(str(qty_used))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid consumption quantity")

    if not qty_used.is_finite() or qty_used <= 0:
        raise ValueError("Consumption quantity must be positive")

    # Validate operation sequence
    if not isinstance(operation_seq, int) or operation_seq <= 0:
        raise ValueError("Invalid operation sequence")

    # Check production order
    order = session.get(ProductionOrder, production_order)

    if order is None:
        raise LookupError("Production order not found")

    # Lock lot row to prevent concurrent over-consumption
    lot = session.execute(
        select(Lot)
        .where(Lot.lot_id == lot_id)
        .with_for_update()
    ).scalar_one_or_none()

    if lot is None:
        raise LookupError("Lot not found")

    # Reject lots on hold
    if lot.status == "hold":
        raise PermissionError("Cannot consume a lot on hold")

    # Only available or released lots can be consumed
    if lot.status not in ("available", "released"):
        raise ValueError("Lot is not available for consumption")

    # Check available quantity
    available_qty = Decimal(str(lot.quantity))

    if qty_used > available_qty:
        raise ValueError(
            "Consumption quantity exceeds available quantity"
        )

    # Deduct consumed quantity
    remaining_qty = available_qty - qty_used
    lot.quantity = remaining_qty

    # Update lot status when fully consumed
    if remaining_qty == Decimal("0"):
        lot.status = "consumed"

    consumed_at = datetime.now(timezone.utc)

    # Create genealogy record
    consumption_link = GenealogyLink(
        link_type="consume",
        parent_lot_id=lot.lot_id,
        child_lot_id=None,
        po_id=order.po_id,
        operation_seq=operation_seq,
        serial_no=None,
        qty=qty_used,
        created_at=consumed_at
    )

    session.add(consumption_link)
    session.flush()

    return consumption_link
