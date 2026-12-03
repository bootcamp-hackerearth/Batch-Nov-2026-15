
from decimal import Decimal

from trace.forward import forward_trace


def recall_scope(start_lot_id, genealogy_links, shipment_lines, lots):
    """
    Calculate the recall scope for a starting lot.

    All input data is supplied by the caller.
    This function does not access or modify the database.
    """

    trace_result = forward_trace(
        start_lot_id,
        genealogy_links,
        shipment_lines
    )

    reached_lot_ids = trace_result["lot_ids"]
    reached_serials = trace_result["serial_nos"]

    # Find shipment lines containing reached serials or lots
    affected_shipments = {
        line.ship_id
        for line in shipment_lines
        if (
            line.serial_no in reached_serials
            or line.lot_id in reached_lot_ids
        )
    }

    # Calculate available stock in the reached lots
    in_stock_qty = sum(
        (
            lot.quantity
            for lot in lots
            if (
                lot.lot_id in reached_lot_ids
                and lot.status == "available"
            )
        ),
        Decimal("0")
    )

    return {
        "serials": reached_serials,
        "shipments": affected_shipments,
        "in_stock_qty": in_stock_qty
    }
