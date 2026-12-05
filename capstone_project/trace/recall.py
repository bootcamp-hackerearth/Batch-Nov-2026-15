
from decimal import Decimal

from trace.forward import forward_trace


def recall_scope(
    start_lot_id,
    genealogy_links,
    shipment_lines,
    lots,
    serials=None,
    shipments=None
):
    serials = serials or []
    shipments = shipments or []

    # Find every lot and serial affected by the starting lot.
    result = forward_trace(
        start_lot_id=start_lot_id,
        genealogy_links=genealogy_links,
        shipment_lines=shipment_lines,
        serials=serials
    )

    affected_lot_ids = result["lot_ids"]
    affected_serials = result["serial_nos"]

    # Include only shipment lines containing an affected lot or serial.
    affected_lines = [
        line
        for line in shipment_lines
        if (
            line.lot_id in affected_lot_ids
            or line.serial_no in affected_serials
        )
    ]

    shipment_ids = {
        line.ship_id
        for line in affected_lines
    }

    # Find customers belonging to those shipments only.
    customer_ids = {
        shipment.customer_id
        for shipment in shipments
        if shipment.ship_id in shipment_ids
    }

    # Calculate remaining stock across all affected lots.
    in_stock_qty = sum(
        (
            Decimal(str(lot.quantity))
            for lot in lots
            if (
                lot.lot_id in affected_lot_ids
                and lot.status == "available"
            )
        ),
        Decimal("0")
    )

    return {
        "lot_id": start_lot_id,
        "lot_ids": affected_lot_ids,
        "serials": affected_serials,
        "shipments": shipment_ids,
        "customer_ids": customer_ids,
        "in_stock_qty": in_stock_qty
    }
