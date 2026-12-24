"""Backward trace algorithm for production genealogy (F-06, R-07)."""

from collections import deque
from contextlib import contextmanager
import time
from typing import Iterable, Iterator, Optional

from traceability.ids import is_valid_uuid, normalize_uuid
from traceability.serials.serial import Serial
from traceability.trace.genealogy_link import GenealogyLink

TRACE_TIMEOUT_SECONDS: float = 300.0


class TraceTimeoutError(TimeoutError):
    """Raised when a trace query breaches TRACE_TIMEOUT_SECONDS (R-07)."""


@contextmanager
def enforce_trace_sla(timeout_seconds: float = TRACE_TIMEOUT_SECONDS) -> Iterator[None]:
    """Ensure trace execution completes within the allowed SLA window (R-07)."""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    start = time.perf_counter()
    yield
    elapsed = time.perf_counter() - start
    if elapsed > timeout_seconds:
        raise TraceTimeoutError(
            f"Trace query exceeded SLA limit of {timeout_seconds}s (took {elapsed:.4f}s)"
        )


def backward_trace(
    start_node: str,
    genealogy_links: Iterable[GenealogyLink],
    serials: Optional[Iterable[Serial]] = None,
    timeout_seconds: float = TRACE_TIMEOUT_SECONDS,
) -> dict[str, list]:
    """
    Trace a serial number or UUID lot backwards to its parent lots
    and associated production orders, recursively up to raw material.
    """
    if not isinstance(start_node, str) or not start_node.strip():
        raise ValueError("start_node must be a non-empty UUID lot_id or serial_no string")

    with enforce_trace_sla(timeout_seconds):
        links = list(genealogy_links)
        serial_po_map: dict[str, str] = (
            {s.serial_no: s.po_id for s in serials} if serials else {}
        )

        queue: deque[tuple[str, str]] = deque()
        visited: set[tuple[str, str]] = set()

        if is_valid_uuid(start_node):
            norm_lot_id = normalize_uuid(start_node, "start_node")
            queue.append(("LOT", norm_lot_id))
            visited.add(("LOT", norm_lot_id))
        else:
            clean_serial = start_node.strip()
            queue.append(("SERIAL", clean_serial))
            visited.add(("SERIAL", clean_serial))
            if clean_serial in serial_po_map:
                po_id = serial_po_map[clean_serial]
                queue.append(("PO", po_id))
                visited.add(("PO", po_id))

        discovered_lots: list[str] = []
        discovered_orders: list[str] = []

        while queue:
            node_type, node_id = queue.popleft()

            for link in links:
                matched = False
                if node_type == "SERIAL" and link.serial_no == node_id:
                    matched = True
                elif node_type == "LOT" and link.child_lot_id == node_id:
                    matched = True
                elif (
                    node_type == "PO"
                    and link.po_id == node_id
                    and link.parent_lot_id is not None
                ):
                    matched = True

                if not matched:
                    continue

                if link.po_id is not None:
                    if link.po_id not in discovered_orders:
                        discovered_orders.append(link.po_id)
                    if ("PO", link.po_id) not in visited:
                        visited.add(("PO", link.po_id))
                        queue.append(("PO", link.po_id))

                parent_lot = link.parent_lot_id
                if parent_lot is not None:
                    if parent_lot not in discovered_lots:
                        discovered_lots.append(parent_lot)
                    if ("LOT", parent_lot) not in visited:
                        visited.add(("LOT", parent_lot))
                        queue.append(("LOT", parent_lot))

        return {
            "lots": discovered_lots,
            "production_orders": discovered_orders,
        }