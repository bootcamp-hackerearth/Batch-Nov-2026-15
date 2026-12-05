# MFG-CP-03 Interactive Menu-Driven CLI (match/case Controller for F-01 through F-08)
from pathlib import Path
import sys
from typing import Any

try:
    from traceability.config import PROJECT_NAME
    from traceability.holds.hold import place_hold, release_lot
    from traceability.lots.lot import create_lot
    from traceability.lots.merge import merge_lots
    from traceability.lots.split import split_lot
    from traceability.production.consume import consume_lot
    from traceability.production.orders import (
        complete_production_order,
        create_production_order,
        start_production_order,
    )
    from traceability.serials.serial import calculate_check_digit, is_valid_serial
    from traceability.shipments.ship import create_shipment
    from traceability.storage.json_store import empty_state, load_state, save_state
    from traceability.trace.backward import resolve_lot_id_from_target, trace_backward
    from traceability.trace.forward import trace_forward
    from traceability.trace.recall import generate_recall_report
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from traceability.config import PROJECT_NAME  # type: ignore[no-redef]
    from traceability.holds.hold import place_hold, release_lot  # type: ignore[no-redef]
    from traceability.lots.lot import create_lot  # type: ignore[no-redef]
    from traceability.lots.merge import merge_lots  # type: ignore[no-redef]
    from traceability.lots.split import split_lot  # type: ignore[no-redef]
    from traceability.production.consume import consume_lot  # type: ignore[no-redef]
    from traceability.production.orders import (  # type: ignore[no-redef]
        complete_production_order,
        create_production_order,
        start_production_order,
    )
    from traceability.serials.serial import calculate_check_digit, is_valid_serial  # type: ignore[no-redef]
    from traceability.shipments.ship import create_shipment  # type: ignore[no-redef]
    from traceability.storage.json_store import empty_state, load_state, save_state  # type: ignore[no-redef]
    from traceability.trace.backward import resolve_lot_id_from_target, trace_backward  # type: ignore[no-redef]
    from traceability.trace.forward import trace_forward  # type: ignore[no-redef]
    from traceability.trace.recall import generate_recall_report  # type: ignore[no-redef]


STATE_FILE = Path("data/traceability_state.json")


def ensure_state_keys(state: dict[str, Any]) -> dict[str, Any]:
    """Guarantee all top-level collections exist in memory and loaded JSON files."""
    state.setdefault("lots", {})
    state.setdefault("production_orders", {})
    state.setdefault("serials", {})
    state.setdefault("shipments", {})
    state.setdefault("genealogy_links", [])
    return state


def build_initial_state() -> dict[str, Any]:
    """Seed one starter raw material lot so live demos work immediately."""
    state = ensure_state_keys(empty_state())
    lots_list: list[dict[str, Any]] = []
    starter = create_lot(lots_list, "STEEL-01", "SUP-A", "BATCH-101", 100.0)
    state["lots"][starter["lot_id"]] = starter
    return state


def read_id(prompt: str, default: str = "") -> str:
    """Normalize identifier inputs (trim whitespace and uppercase) for case-insensitive CLI lookups."""
    raw = input(prompt).strip().upper()
    return raw or default


def read_float(prompt: str) -> float:
    """Safely parse numeric user input with a clear validation message."""
    raw = input(prompt).strip()
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Rejected (422): '{raw}' is not a valid number") from exc


def print_menu() -> None:
    print("\n" + "=" * 60)
    print(f"  {PROJECT_NAME} — Interactive Menu")
    print("=" * 60)
    print("  1. View Current Lots, Orders, Serials & Shipments")
    print("  2. Receive New Raw Material Lot      [F-01 | R-03]")
    print("  3. Place or Release QA Hold          [F-08 | R-02]")
    print("  4. Split a Lot                       [F-04 | R-01]")
    print("  5. Merge Two Lots                    [F-04 | R-04]")
    print("  6. Consume Lot into Production Order [F-03]")
    print("  7. Generate / Check Finished Serial  [F-02 | R-08]")
    print("  8. Ship Finished Lot to Customer     [F-05]")
    print("  9. Trace Backward/Forward & Recall   [F-06 | F-07]")
    print(" 10. Save / Load JSON File             [Persistence]")
    print("  0. Exit")
    print("=" * 60)


def run_menu() -> None:
    state = build_initial_state()
    print("Loaded starter lot: LOT-001 (STEEL-01, SUP-A, BATCH-101, qty=100.0)")

    while True:
        print_menu()
        choice = input("Select an option (0-10): ").strip()

        try:
            match choice:
                case "1":
                    print("\n--- LOTS ---")
                    for lot in state["lots"].values():
                        print(" ", lot)
                    print("--- PRODUCTION ORDERS ---")
                    for po in state["production_orders"].values():
                        print(" ", po)
                    print("--- SERIALS ---")
                    for sn in state["serials"].values():
                        print(" ", sn)
                    print("--- SHIPMENTS ---")
                    for sh in state["shipments"].values():
                        print(" ", sh)
                    print("--- GENEALOGY LINKS ---")
                    for link in state["genealogy_links"]:
                        print(" ", link)

                case "2":
                    item_id = read_id("Item ID (e.g., STEEL-01): ", default="STEEL-01")
                    supplier_id = read_id("Supplier ID (e.g., SUP-A): ", default="SUP-A")
                    lot_number = read_id("Supplier Batch/Lot No (e.g., BATCH-102): ")
                    qty = read_float("Quantity (e.g., 50): ")

                    existing_lots = list(state["lots"].values())
                    new_lot = create_lot(existing_lots, item_id, supplier_id, lot_number, qty)
                    state["lots"][new_lot["lot_id"]] = new_lot
                    print("Created:", new_lot)

                case "3":
                    lot_id = read_id("Lot ID (e.g., LOT-001): ")
                    lot = state["lots"].get(lot_id)
                    if lot is None:
                        print(f"Lot {lot_id} not found.")
                        continue

                    action = input("Type 'hold' or 'release': ").strip().lower()
                    if action == "hold":
                        reason = input("Hold reason (e.g., Surface scratch): ").strip()
                        print("Updated:", place_hold(lot, reason))
                    elif action == "release":
                        qa_ref = read_id("QA approval code (e.g., QA-PASS-2026): ")
                        print("Updated:", release_lot(lot, qa_ref))
                    else:
                        print("Invalid action. Enter 'hold' or 'release'.")

                case "4":
                    lot_id = read_id("Parent Lot ID to split (e.g., LOT-001): ")
                    parent = state["lots"].get(lot_id)
                    if parent is None:
                        print(f"Lot {lot_id} not found.")
                        continue

                    raw_parts = input("Child quantities comma-separated (e.g., 60,40): ").strip()
                    try:
                        quantities = [float(x.strip()) for x in raw_parts.split(",") if x.strip()]
                    except ValueError as exc:
                        raise ValueError("Rejected (422): Enter comma-separated numbers like 60,40") from exc

                    children, links = split_lot(parent, quantities)
                    for child in children:
                        state["lots"][child["lot_id"]] = child
                    state["genealogy_links"].extend(links)
                    print("Split successful! Created:", [c["lot_id"] for c in children])

                case "5":
                    id_a = read_id("First Lot ID (e.g., LOT-001-S2): ")
                    id_b = read_id("Second Lot ID (e.g., LOT-002): ")
                    new_id = read_id("New Merged Lot ID (e.g., LOT-003): ")

                    lot_a = state["lots"].get(id_a)
                    lot_b = state["lots"].get(id_b)
                    if lot_a is None or lot_b is None:
                        print("One or both Lot IDs were not found.")
                        continue

                    merged, links = merge_lots([lot_a, lot_b], new_id, lots_by_id=state["lots"])
                    state["lots"][merged["lot_id"]] = merged
                    state["genealogy_links"].extend(links)
                    print("Merged Lot:", merged)

                case "6":
                    po_id = read_id("Production Order ID (e.g., PO-2026-01): ", default="PO-2026-01")
                    comp_id = read_id("Component Lot ID to consume (e.g., LOT-001-S1): ")
                    fin_id = read_id("Finished Lot ID to produce (e.g., FIN-501): ", default="FIN-501")
                    fin_item = read_id("Finished Item ID (e.g., GEAR-X): ", default="GEAR-X")
                    used_qty = read_float("Quantity to consume (e.g., 40): ")

                    if po_id not in state["production_orders"]:
                        create_production_order(state["production_orders"], po_id, fin_item, used_qty)

                    if state["production_orders"][po_id]["status"] == "planned":
                        start_production_order(state["production_orders"], po_id)

                    link = consume_lot(state["lots"], comp_id, fin_id, used_qty, po_id)
                    state["genealogy_links"].append(link)
                    complete_production_order(state["production_orders"], po_id, used_qty)

                    if fin_id not in state["lots"]:
                        state["lots"][fin_id] = {
                            "lot_id": fin_id,
                            "item_id": fin_item,
                            "qty": used_qty,
                            "status": "available",
                            "po_id": po_id,
                            "serial_numbers": [],
                        }
                    else:
                        state["lots"][fin_id]["qty"] += used_qty

                    print("Consumed! Link:", link)
                    print("Finished Lot Ready:", state["lots"][fin_id])

                case "7":
                    mode = input("Type 'create' to generate serial or 'check' to validate: ").strip().lower()
                    if mode == "create":
                        fin_id = read_id("Finished Lot ID (e.g., FIN-501): ")
                        prefix = read_id("Prefix (PRODUCT-YYYYMMDD-NNNNNN, e.g., GEARX-20261204-000001): ")
                        check = calculate_check_digit(prefix)
                        serial_no = f"{prefix}-{check}"
                        if not is_valid_serial(serial_no):
                            raise ValueError(
                                "Rejected (422 [Invalid Serial]): Use PRODUCT-YYYYMMDD-NNNNNN with a valid calendar date"
                            )
                        state["serials"][serial_no] = {"serial_no": serial_no, "lot_id": fin_id}
                        if fin_id in state["lots"]:
                            state["lots"][fin_id].setdefault("serial_numbers", []).append(serial_no)
                        print(f"Generated Valid Serial: {serial_no} (check digit={check})")
                    else:
                        serial_no = read_id("Enter full serial to verify: ")
                        print(f"Valid serial? {is_valid_serial(serial_no)}")

                case "8":
                    ship_id = read_id("Shipment ID (e.g., SHIP-01): ", default="SHIP-01")
                    customer_id = read_id("Customer ID (e.g., CUST-ACME): ", default="CUST-ACME")
                    lot_id = read_id("Finished Lot ID to ship (e.g., FIN-501): ")
                    if lot_id not in state["lots"]:
                        print(f"Lot {lot_id} not found.")
                        continue
                    ship_qty = read_float("Ship Quantity (e.g., 20): ")

                    record = create_shipment(state["shipments"], state["lots"], ship_id, customer_id, lot_id, ship_qty)
                    print("Shipment Created:", record)

                case "9":
                    target_input = read_id(
                        "Enter Lot ID or Serial No to trace/recall (e.g., LOT-001, FIN-501, or GEARX-20261204-000001-3): "
                    )
                    resolved_lot = resolve_lot_id_from_target(target_input, state["serials"])
                    upstream = list(
                        trace_backward(
                            target_input,
                            state["genealogy_links"],
                            serials_by_id=state["serials"],
                        )
                    )
                    downstream = list(trace_forward(resolved_lot, state["genealogy_links"]))
                    report = generate_recall_report(
                        resolved_lot,
                        state["genealogy_links"],
                        state["shipments"],
                        lots_by_id=state["lots"],
                        serials_by_id=state["serials"],
                    )
                    print("Backward Trace (Upstream):", upstream)
                    print("Forward Trace (Downstream):", downstream)
                    print("Recall Report:", report)

                case "10":
                    action = input("Type 'save' or 'load': ").strip().lower()
                    if action == "save":
                        saved = save_state(state, STATE_FILE)
                        print(f"Saved state to {saved}")
                    elif action == "load":
                        state = ensure_state_keys(load_state(STATE_FILE))
                        print(f"Loaded state from {STATE_FILE}")
                    else:
                        print("Invalid option. Enter 'save' or 'load'.")

                case "0":
                    print("Exiting MFG-CP-03 menu.")
                    break

                case _:
                    print("Invalid option. Please choose a number from 0 to 10.")

        except ValueError as err:
            print(f"\n[RULE VIOLATION CAUGHT] {err}")
        except Exception as err:
            print(f"\n[ERROR] {err}")


if __name__ == "__main__":
    run_menu()