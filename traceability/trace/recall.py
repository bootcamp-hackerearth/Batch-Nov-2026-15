
from trace.forward import forward_trace


def recall_scope(
    start_lot_id,
    lots,
    genealogy_links,
    consumptions,
    serials,
    shipment_items,
    shipments
):
    """
    Generate a recall report for an affected component lot.

    Returns affected serials, shipments, customers
    and the quantity still in stock.
    """

    result = forward_trace(
        start_lot_id,
        lots,
        genealogy_links,
        consumptions,
        serials,
        shipment_items,
        shipments
    )

    lot_lookup = {
        lot.lot_id: lot
        for lot in lots
    }

    in_stock_qty = sum(
        (
            lot_lookup[lot_id].quantity
            for lot_id in result["reached_lot_ids"]
            if lot_id in lot_lookup
            and lot_lookup[lot_id].status.value == "available"
        ),
        start=0
    )

    return {
        "affected_lot_id": start_lot_id,
        "serials": result["serials"],
        "shipments": [
            shipment.shipment_id
            for shipment in result["shipments"]
        ],
        "customers": result["customers"],
        "in_stock_qty": in_stock_qty
    }
