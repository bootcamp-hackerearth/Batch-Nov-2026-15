# F-07: Recall Scope Report (Impacted Lots, Serials, Stock, Shipments, and Customers)
from typing import Any

try:
    from traceability.trace.forward import trace_forward
except ImportError:
    from forward import trace_forward  # type: ignore[no-redef]


def generate_recall_report(
    suspect_lot_id: str,
    genealogy_links: list[dict[str, Any]],
    shipments_by_id: dict[str, dict[str, Any]],
    lots_by_id: dict[str, dict[str, Any]] | None = None,
    serials_by_id: dict[str, dict[str, Any]] | None = None,
    max_depth: int | None = None,
    timeout_seconds: float | None = None,
) -> dict[str, Any]:
    impacted_lots: list[str] = list(
        trace_forward(
            suspect_lot_id,
            genealogy_links,
            max_depth=max_depth,
            timeout_seconds=timeout_seconds,
        )
    )
    impacted_set: set[str] = set(impacted_lots)

    affected_shipments: list[dict[str, Any]] = [
        ship for ship in shipments_by_id.values()
        if ship["lot_id"] in impacted_set
    ]
    affected_customers: list[str] = sorted(
        {ship["customer_id"] for ship in affected_shipments}
    )

    # Collect impacted serial numbers from serial registry, finished lots, and shipments
    serial_set: set[str] = set()
    if serials_by_id:
        for serial_no, record in serials_by_id.items():
            if record.get("lot_id") in impacted_set:
                serial_set.add(serial_no)

    if lots_by_id:
        for lot_id in impacted_set:
            lot = lots_by_id.get(lot_id, {})
            for serial_no in lot.get("serial_numbers", []):
                serial_set.add(serial_no)

    for ship in affected_shipments:
        if ship.get("serial_no"):
            serial_set.add(ship["serial_no"])
        for serial_no in ship.get("serial_numbers", []):
            serial_set.add(serial_no)

    # Calculate remaining unshipped stock across impacted lots
    qty_in_stock: float = 0.0
    if lots_by_id:
        qty_in_stock = round(
            sum(
                float(lots_by_id[lot_id].get("qty", 0.0))
                for lot_id in impacted_set
                if lot_id in lots_by_id
            ),
            4,
        )

    return {
        "suspect_lot_id": suspect_lot_id,
        "impacted_lots": impacted_lots,
        "affected_serials": sorted(serial_set),
        "qty_in_stock": qty_in_stock,
        "affected_shipments": affected_shipments,
        "affected_customers": affected_customers,
    }


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    lots = {
        "LOT-001": {"lot_id": "LOT-001", "qty": 0.0, "status": "consumed"},
        "LOT-001-S1": {"lot_id": "LOT-001-S1", "qty": 20.0, "status": "available"},
        "FIN-501": {
            "lot_id": "FIN-501",
            "qty": 20.0,
            "status": "available",
            "serial_numbers": ["GEARX-20261203-000001-4", "GEARX-20261203-000002-5"],
        },
    }
    shipments = {
        "SHIP-01": {
            "ship_id": "SHIP-01",
            "customer_id": "CUST-ACME",
            "lot_id": "FIN-501",
            "qty": 20.0,
            "serial_no": "GEARX-20261203-000001-4",
        },
        "SHIP-02": {
            "ship_id": "SHIP-02",
            "customer_id": "CUST-BETA",
            "lot_id": "FIN-999",
            "qty": 10.0,
        },
    }
    report = generate_recall_report("LOT-001", links, shipments, lots_by_id=lots)
    print("Recall report:", report)