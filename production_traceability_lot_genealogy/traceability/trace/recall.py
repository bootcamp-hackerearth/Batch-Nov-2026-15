"""Recall scope calculation for production genealogy."""
from typing import Iterable
from traceability.lots.lot import Lot
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.genealogy_link import GenealogyLink
from traceability.trace.forward import forward_trace


def calculate_recall_scope(
    start_lot_id: int,
    genealogy_links: Iterable[GenealogyLink],
    lots: Iterable[Lot],
    shipment_lines: Iterable[ShipmentLine],
    shipments: Iterable[Shipment],
) -> dict:
    """
    Identify affected lots, serials, shipments and customers
    when a particular lot needs to be recalled.

    Args:
        start_lot_id: Lot ID from which the recall begins.
        genealogy_links: Production genealogy relationships.
        lots: Available lot records.
        shipment_lines: Shipment line records.
        shipments: Shipment header records.

    Returns:
        A dictionary containing the recall scope and
        the quantity remaining in affected available lots.
    """

    # Find all downstream lots, production orders and serials.
    trace_result = forward_trace(start_lot_id, genealogy_links)

    affected_lots = set(trace_result["lots"])
    affected_serials = set(trace_result["serials"])

    # Calculate the quantity still in stock.
    in_stock_qty = 0

    for lot in lots:
        if (
            lot.lot_id in affected_lots
            and lot.status.upper() == "AVAILABLE"
        ):
            in_stock_qty += lot.quantity

    # Identify shipment IDs containing affected lots or serials.
    affected_shipment_ids = []

    for line in shipment_lines:
        if (
            line.lot_id in affected_lots
            or line.serial_no in affected_serials
        ):
            if line.ship_id not in affected_shipment_ids:
                affected_shipment_ids.append(line.ship_id)

    # Map shipment IDs to their customer IDs.
    customer_ids = []
    shipment_customer_map = {
        shipment.ship_id: shipment.customer_id
        for shipment in shipments
    }

    for shipment_id in affected_shipment_ids:
        customer_id = shipment_customer_map.get(shipment_id)

        if (
            customer_id is not None
            and customer_id not in customer_ids
        ):
            customer_ids.append(customer_id)

    return {
        "lots": trace_result["lots"],
        "production_orders": trace_result["production_orders"],
        "serials": trace_result["serials"],
        "shipments": affected_shipment_ids,
        "customers": customer_ids,
        "in_stock_qty": in_stock_qty,
    }