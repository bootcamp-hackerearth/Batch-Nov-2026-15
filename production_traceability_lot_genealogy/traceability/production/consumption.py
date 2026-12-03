import uuid
from decimal import Decimal
from sqlalchemy import select

from traceability.production.models import Consumption
from traceability.lots.models import Lot


def consume_lot(session, po_id, operation_seq, lot_id, qty_used):
    qty_used = Decimal(str(qty_used))

    if qty_used <= 0:
        raise ValueError("Quantity must be greater than zero")

    try:
        lot = session.execute(
            select(Lot)
            .where(Lot.lot_id == lot_id)
            .with_for_update()
        ).scalar_one()

        available_qty = Decimal(str(lot.quantity))

        if qty_used > available_qty:
            raise ValueError("Insufficient lot quantity")

        if lot.status not in ("available", "released"):
            raise ValueError("Lot is not available for consumption")

        lot.quantity = available_qty - qty_used

        record = Consumption(
            consumption_id=str(uuid.uuid4()),
            po_id=po_id,
            operation_seq=operation_seq,
            lot_id=lot_id,
            qty_used=qty_used
        )

        session.add(record)
        session.commit()

        return record

    except Exception:
        session.rollback()
        raise