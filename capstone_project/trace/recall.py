from decimal import Decimal

from trace.forward import forward_trace


RECALL_MAX_DEPTH = 20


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

    result = forward_trace(
        start_lot_id=start_lot_id,
        genealogy_links=genealogy_links,
        shipment_lines=shipment_lines,
        serials=serials,
        max_depth=RECALL_MAX_DEPTH
    )

    affected_lines = [
        line
        for line in shipment_lines
        if (
            line.lot_id == start_lot_id
            or line.serial_no in result["serial_nos"]
        )
    ]

    shipment_ids = {
        line.ship_id for line in affected_lines
    }

    customer_ids = {
        shipment.customer_id
        for shipment in shipments
        if shipment.ship_id in shipment_ids
    }

    # Calculate direct shipments from the recalled lot.
    shipped_quantity = sum(
        (
            Decimal(str(line.qty))
            for line in affected_lines
            if line.lot_id == start_lot_id
        ),
        Decimal("0")
    )

    # Lot.quantity already reflects material consumed in production.
    original_lot = next(
        (lot for lot in lots if lot.lot_id == start_lot_id),
        None
    )

    if original_lot is None:
        raise LookupError("Recalled lot not found")

    in_stock_qty = (
        Decimal(str(original_lot.quantity)) - shipped_quantity
    )

    if in_stock_qty < 0:
        in_stock_qty = Decimal("0")

    return {
        "lot_id": start_lot_id,
        "serials": result["serial_nos"],
        "shipments": shipment_ids,
        "customer_ids": customer_ids,
        "in_stock_qty": in_stock_qty
    }