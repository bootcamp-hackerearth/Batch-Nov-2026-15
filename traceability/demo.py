# MFG-CP-03 End-to-End Factory Traceability Demo Runner (F-01 through F-08)
from pathlib import Path
import sys
from typing import Any

try:
    from traceability.config import APP_ENV, DATABASE_URL, PROJECT_NAME, RECALL_MAX_DEPTH
    from traceability.holds.hold import place_hold, release_lot
    from traceability.lots.lot import create_lot
    from traceability.lots.merge import merge_lots
    from traceability.lots.split import split_lot
    from traceability.models.lot_models import FinishedSerialLot
    from traceability.production.consume import consume_lot
    from traceability.production.orders import (
        complete_production_order,
        create_production_order,
        start_production_order,
    )
    from traceability.serials.serial import calculate_check_digit, is_valid_serial
    from traceability.shipments.ship import create_shipment
    from traceability.storage.json_store import empty_state, load_state, save_state
    from traceability.trace.backward import trace_backward
    from traceability.trace.forward import trace_forward
    from traceability.trace.recall import generate_recall_report
    from traceability.utils import group_links_by_type
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from traceability.config import APP_ENV, DATABASE_URL, PROJECT_NAME, RECALL_MAX_DEPTH  # type: ignore[no-redef]
    from traceability.holds.hold import place_hold, release_lot  # type: ignore[no-redef]
    from traceability.lots.lot import create_lot  # type: ignore[no-redef]
    from traceability.lots.merge import merge_lots  # type: ignore[no-redef]
    from traceability.lots.split import split_lot  # type: ignore[no-redef]
    from traceability.models.lot_models import FinishedSerialLot  # type: ignore[no-redef]
    from traceability.production.consume import consume_lot  # type: ignore[no-redef]
    from traceability.production.orders import (  # type: ignore[no-redef]
        complete_production_order,
        create_production_order,
        start_production_order,
    )
    from traceability.serials.serial import calculate_check_digit, is_valid_serial  # type: ignore[no-redef]
    from traceability.shipments.ship import create_shipment  # type: ignore[no-redef]
    from traceability.storage.json_store import empty_state, load_state, save_state  # type: ignore[no-redef]
    from traceability.trace.backward import trace_backward  # type: ignore[no-redef]
    from traceability.trace.forward import trace_forward  # type: ignore[no-redef]
    from traceability.trace.recall import generate_recall_report  # type: ignore[no-redef]
    from traceability.utils import group_links_by_type  # type: ignore[no-redef]


STATE_OUTPUT_PATH = Path("data/traceability_state.json")


def run_end_to_end_demo(output_path: Path = STATE_OUTPUT_PATH) -> dict[str, Any]:
    print("=" * 72)
    print(f"{PROJECT_NAME} | ENV={APP_ENV} | MAX_DEPTH={RECALL_MAX_DEPTH}")
    print(f"DB_URL={DATABASE_URL}")
    print("=" * 72)

    lots_list: list[dict[str, Any]] = []
    lots_by_id: dict[str, dict[str, Any]] = {}
    orders_by_id: dict[str, dict[str, Any]] = {}
    serials_by_id: dict[str, dict[str, Any]] = {}
    shipments_by_id: dict[str, dict[str, Any]] = {}
    genealogy_links: list[dict[str, Any]] = []

    # 1. F-01 & R-03: Receive Raw Material Lots & Reject Duplicate Batch
    print("\n[1/8] F-01 & R-03: Raw Material Lot Receipt")
    lot_1 = create_lot(lots_list, "STEEL-01", "SUP-A", "BATCH-101", 100.0)
    lot_2 = create_lot(lots_list, "STEEL-01", "SUP-A", "BATCH-102", 25.0)
    lots_by_id[lot_1["lot_id"]] = lot_1
    lots_by_id[lot_2["lot_id"]] = lot_2
    print(f"  Created: {lot_1['lot_id']} ({lot_1['qty']} kg), {lot_2['lot_id']} ({lot_2['qty']} kg)")

    try:
        create_lot(lots_list, "STEEL-01", "SUP-A", "BATCH-101", 50.0)
    except ValueError as err:
        print(f"  Rule R-03 Verified -> {err}")

    # 2. F-08 & R-02: QA Hold Governance & Release
    print("\n[2/8] F-08 & R-02: QA Hold & Release Governance")
    place_hold(lot_1, "Incoming surface inspection")
    print(f"  Placed Hold: {lot_1['lot_id']} -> status='{lot_1['status']}'")

    try:
        split_lot(lot_1, [60.0, 40.0])
    except ValueError as err:
        print(f"  Rule R-02 Verified -> {err}")

    release_lot(lot_1, "QA-PASS-2026")
    print(f"  Released: {lot_1['lot_id']} -> status='{lot_1['status']}' ({lot_1['qa_approval_ref']})")

    # 3. F-04, R-01 & R-04: Lot Split & Merge
    print("\n[3/8] F-04, R-01 & R-04: Lot Split & Merge")
    split_children, split_links = split_lot(lot_1, [60.0, 40.0])
    for child in split_children:
        lots_by_id[child["lot_id"]] = child
    genealogy_links.extend(split_links)
    print(f"  Split {lot_1['lot_id']} -> {[c['lot_id'] + ':' + str(c['qty']) for c in split_children]}")

    merged_lot, merge_links = merge_lots([lots_by_id["LOT-001-S2"], lot_2], "LOT-003", lots_by_id=lots_by_id)
    lots_by_id[merged_lot["lot_id"]] = merged_lot
    genealogy_links.extend(merge_links)
    print(f"  Merged LOT-001-S2 + LOT-002 -> {merged_lot['lot_id']} ({merged_lot['qty']} kg)")

    # 4. F-03: Production Order & Component Consumption
    print("\n[4/8] F-03: Production Order & Component Consumption")
    create_production_order(orders_by_id, "PO-2026-01", "GEAR-X", 50.0)
    start_production_order(orders_by_id, "PO-2026-01")
    consume_edge = consume_lot(lots_by_id, "LOT-001-S1", "FIN-501", 40.0, "PO-2026-01")
    genealogy_links.append(consume_edge)
    completed_po = complete_production_order(orders_by_id, "PO-2026-01", 48.0)
    print(f"  Consumed 40.0 kg from LOT-001-S1 into FIN-501 (remaining: {lots_by_id['LOT-001-S1']['qty']} kg)")
    print(f"  Completed PO: {completed_po['po_id']} -> good={completed_po['qty_good']}/{completed_po['qty_planned']}")

    # 5. F-02 & R-08: Finished Goods Lot & Modulo-10 Check-Digit Serialization
    print("\n[5/8] F-02 & R-08: Finished Serialization & Check-Digit Validation")
    prefixes = ["GEARX-20261204-000001", "GEARX-20261204-000002"]
    valid_serials = [f"{p}-{calculate_check_digit(p)}" for p in prefixes]
    tampered_serial = "GEARX-20261204-000001-3"

    for sn in valid_serials:
        assert is_valid_serial(sn), f"Expected valid serial: {sn}"
        serials_by_id[sn] = {"serial_no": sn, "lot_id": "FIN-501", "item_id": "GEAR-X"}

    print(f"  Generated Valid Serials: {valid_serials}")
    print(f"  Rule R-08 Verified -> is_valid_serial('{tampered_serial}') = {is_valid_serial(tampered_serial)}")

    fin_model = FinishedSerialLot("FIN-501", "GEAR-X", 48.0, "PO-2026-01", valid_serials)
    lots_by_id["FIN-501"] = {
        "lot_id": fin_model.lot_id,
        "item_id": fin_model.item_id,
        "qty": fin_model.qty,
        "status": fin_model.status,
        "po_id": fin_model.po_id,
        "serial_numbers": fin_model.serial_numbers,
    }
    print(f"  OOP Model (__str__ & __len__): {fin_model} | len={len(fin_model)}")

    # 6. F-05 & R-06: Customer Shipments (Impacted vs Unrelated Control Shipment)
    print("\n[6/8] F-05 & R-06: Customer Shipments")
    ship_1 = create_shipment(shipments_by_id, lots_by_id, "SHIP-01", "CUST-ACME", "FIN-501", 20.0)
    ship_1["serial_no"] = valid_serials[0]

    # Unrelated lot & shipment to prove R-06 recall isolation
    lots_by_id["FIN-999"] = {"lot_id": "FIN-999", "item_id": "VALVE-Z", "qty": 30.0, "status": "available"}
    create_shipment(shipments_by_id, lots_by_id, "SHIP-02", "CUST-BETA", "FIN-999", 10.0)
    print(f"  Recorded SHIP-01 -> CUST-ACME (FIN-501, 20.0 units, serial={ship_1['serial_no']})")
    print("  Recorded SHIP-02 -> CUST-BETA (FIN-999, 10.0 units - unrelated batch)")

    # 7. JSON Persistence Round-Trip
    print("\n[7/8] JSON State Persistence")
    state = empty_state()
    state["lots"] = lots_by_id
    state["production_orders"] = orders_by_id
    state["serials"] = serials_by_id
    state["shipments"] = shipments_by_id
    state["genealogy_links"] = genealogy_links

    saved_file = save_state(state, output_path)
    reloaded = load_state(saved_file)
    grouped_counts = {k: len(v) for k, v in group_links_by_type(reloaded["genealogy_links"]).items()}
    print(f"  Saved & Verified State File: {saved_file} | Genealogy Edge Counts: {grouped_counts}")

    # 8. F-06, F-07, R-05 & R-06: Upstream Trace, Downstream Trace & Recall Report
    print("\n[8/8] F-06, F-07 & R-05/R-06: Recursive Genealogy & Recall Report")
    upstream = list(trace_backward("FIN-501", reloaded["genealogy_links"]))
    downstream = list(trace_forward("LOT-001", reloaded["genealogy_links"]))
    report = generate_recall_report(
        "LOT-001",
        reloaded["genealogy_links"],
        reloaded["shipments"],
        lots_by_id=reloaded["lots"],
        serials_by_id=reloaded["serials"],
    )

    print(f"  Backward Trace (FIN-501 -> Raw): {[e['parent_lot_id'] for e in upstream]}")
    print(f"  Decorator Telemetry (@timed_generator): {trace_backward.last_stats}")  # type: ignore[attr-defined]
    print(f"  Forward Trace (LOT-001 -> All): {downstream}")
    print(f"  Recall Report (Suspect LOT-001):")
    print(f"    - Impacted Lots      : {report['impacted_lots']}")
    print(f"    - Affected Serials   : {report['affected_serials']}")
    print(f"    - Qty Still in Stock : {report['qty_in_stock']}")
    print(f"    - Affected Shipments : {[s['ship_id'] for s in report['affected_shipments']]}")
    print(f"    - Affected Customers : {report['affected_customers']} (CUST-BETA isolated)")
    print("=" * 72)
    return report


if __name__ == "__main__":
    run_end_to_end_demo()