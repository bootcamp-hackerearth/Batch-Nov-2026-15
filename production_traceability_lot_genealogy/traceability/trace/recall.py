from sqlalchemy import or_

from traceability.lots.models import Lot
from traceability.shipments.models import ShipmentLine

from traceability.trace.forward import forward_trace


def recall_lot(session, lot_id):

    result = forward_trace(session, lot_id)

    lot_ids = result["lots"]
    serials = result["serials"]

    conditions = [
        ShipmentLine.lot_id.in_(lot_ids)
    ]

    if serials:
        conditions.append(
            ShipmentLine.serial_no.in_(serials)
        )

    shipments = (
        session.query(ShipmentLine)
        .filter(or_(*conditions))
        .all()
    )

    available_lots = (
        session.query(Lot)
        .filter(
            Lot.lot_id.in_(lot_ids),
            Lot.status == "available"
        )
        .all()
    )

    in_stock_qty = sum(
        lot.quantity
        for lot in available_lots
    )

    return {
        "recall_serials": list(serials),
        "shipments": shipments,
        "in_stock_qty": in_stock_qty
    }