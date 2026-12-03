"""Recall scope calculation for production genealogy (F-07, R-06)."""

from typing import Iterable, Optional

from traceability.lots.lot import Lot
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLink


def calculate_recall_scope(
    start_lot_id: int,
    genealogy_links: Iterable[GenealogyLink],
    lots: Iterable[Lot],
    shipment_lines: Iterable[ShipmentLine],
    shipments: Iterable[Shipment],
    serials: Optional[Iterable[Serial]] = None,
) -> dict:
    """
    Identify affected lots, serials, shipments, customers, and available
    in-stock quantity when a lot is recalled (F-07, R-06).
    """
    lot_list = list(lots)
    trace_result = forward_trace(
        start_lot_id=start_lot_id,
        genealogy_links=genealogy_links,
        serials=serials,
        shipment_lines=shipment_lines,
        shipments=shipments,
    )

    affected_lots = set(trace_result["lots"])

    # F-07 / TDD 15: in_stock_qty = sum qty of reached lots with status 'available'
    in_stock_qty = sum(
        lot.quantity
        for lot in lot_list
        if lot.lot_id in affected_lots and lot.status.upper() == "AVAILABLE"
    )

    return {
        "lots": trace_result["lots"],
        "production_orders": trace_result["production_orders"],
        "serials": trace_result["serials"],
        "shipments": trace_result["shipments"],
        "customers": trace_result["customers"],
        "in_stock_qty": in_stock_qty,
    }


def calculate_recall_scope_by_lot_number(
    lot_number: str,
    genealogy_links: Iterable[GenealogyLink],
    lots: Iterable[Lot],
    shipment_lines: Iterable[ShipmentLine],
    shipments: Iterable[Shipment],
    serials: Optional[Iterable[Serial]] = None,
) -> dict:
    """Lookup a lot by lot_number (F-07 / GET /api/v1/recall-scope) and compute recall scope."""
    lot_list = list(lots)
    matching_lots = [lot for lot in lot_list if lot.lot_number == lot_number]
    if not matching_lots:
        raise ValueError(f"Lot number not found: {lot_number}")

    return calculate_recall_scope(
        start_lot_id=matching_lots[0].lot_id,
        genealogy_links=genealogy_links,
        lots=lot_list,
        shipment_lines=shipment_lines,
        shipments=shipments,
        serials=serials,
    )