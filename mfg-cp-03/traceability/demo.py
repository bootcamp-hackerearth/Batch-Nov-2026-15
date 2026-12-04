"""End-to-end walk-through of F-01..F-08 on an in-memory store: `python -m traceability.demo`."""
from __future__ import annotations

import json
from datetime import date
from decimal import Decimal

from .holds.hold import place_hold, release_hold
from .lots.lot import create_lot
from .lots.split import split_lot
from .production.consume import consume_lot
from .production.orders import create_production_order
from .serials.serial import build_serial, register_serial
from .shipments.ship import create_shipment
from .store import TraceabilityStore
from .trace.backward import trace_backward
from .trace.forward import trace_forward
from .trace.recall import recall_scope


def _show(title: str, data) -> None:
    print(f"\n=== {title} ===")
    print(json.dumps(data, indent=2, default=str, sort_keys=True))


def run_demo() -> dict:
    s = TraceabilityStore()
    steel = create_lot(s, item_id="STEEL", lot_number="STEEL-0001", quantity=500, unit="kg",
                       supplier_id="SUP-1", supplier_lot_no="MILL-88")
    resin = create_lot(s, item_id="RESIN", lot_number="RES-77", quantity=100, unit="kg",
                       supplier_id="SUP-2", supplier_lot_no="R-5")
    print(f"F-01 received lots {steel.lot_number} and {resin.lot_number}")

    c1, c2 = split_lot(s, steel.lot_id, [{"quantity": 300}, {"quantity": 200}])
    print(f"F-04 split {steel.lot_number} -> {c1.lot_number} (300) + {c2.lot_number} (200)")

    create_production_order(s, po_id="PO-1001", item_id="PUMP", qty_planned=3)
    consume_lot(s, "PO-1001", c1.lot_id, 10, 120)
    consume_lot(s, "PO-1001", resin.lot_id, 20, 30)
    print("F-03 PO-1001 consumed 120 kg of STEEL-0001-1 and 30 kg of RES-77")

    serials = [register_serial(s, build_serial("PUMP", date(2026, 12, 1), n), "PUMP",
                               "PO-1001").serial_no for n in (1, 2, 3)]
    print(f"F-02 registered serials: {', '.join(serials)}")

    create_shipment(s, "SH-1", "CUST-A", [{"serial_no": serials[0]}], date(2026, 12, 2))
    create_shipment(s, "SH-2", "CUST-B", [{"serial_no": serials[1]}], date(2026, 12, 3))
    print("F-05 shipped one serial each to CUST-A and CUST-B; the third stays in stock")

    _show("BACKWARD TRACE from " + serials[0], trace_backward(s, serial=serials[0]))
    _show("FORWARD TRACE from " + steel.lot_number, trace_forward(s, steel.lot_id))

    place_hold(s, c2.lot_id, "supplier quality alert")
    print(f"\nF-08 {c2.lot_number} on hold ->", end=" ")
    try:
        consume_lot(s, "PO-1001", c2.lot_id, 30, 1)
    except Exception as exc:                                    # noqa: BLE001 - demo output
        print(f"{exc.http_status}: {exc.message}")
    release_hold(s, c2.lot_id, "QA-2026-0042")
    print(f"F-08 released with QA-2026-0042, status now {c2.status.value}")
    place_hold(s, c2.lot_id, "recall quarantine")

    recall = recall_scope(s, "STEEL-0001")
    _show("RECALL SCOPE for STEEL-0001", recall)
    return {"store": s, "recall": recall, "unshipped_serial": serials[2]}


if __name__ == "__main__":
    run_demo()
