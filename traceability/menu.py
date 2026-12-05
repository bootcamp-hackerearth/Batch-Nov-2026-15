# MFG-CP-03 Interactive Menu-Driven CLI (match/case Controller for F-01 through F-08)
from datetime import datetime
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
    from traceability.serials.serial import (
        calculate_check_digit,
        create_serial_record,
        is_valid_serial,
    )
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
    from traceability.serials.serial import (  # type: ignore[no-redef]
        calculate_check_digit,
        create_serial_record,
        is_valid_serial,
    )
    from traceability.shipments.ship import create_shipment  # type: ignore[no-redef]
    from traceability.storage.json_store import empty_state, load_state, save_state  # type: ignore[no-redef]
    from traceability.trace.backward import resolve_lot_id_from_target, trace_backward  # type: ignore[no-redef]
    from traceability.trace.forward import trace_forward  # type: ignore[no-redef]
    from traceability.trace.recall import generate_recall_report  # type: ignore[no-redef]


STATE_FILE = Path("data/traceability_state.json")
DATA_DIR = Path("data")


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
        raise ValueError(f"Rejected (422): '{raw}' is not a valid number (enter digits only, e.g., 50)") from exc


def pause() -> None:
    """Hold the screen so output can be read calmly before returning to the menu."""
    input("\n[Press Enter to return to Main Menu...]")


def ask_retry(choice: str) -> bool:
    """Prompt user to retry the current option after an error or return to Main Menu."""
    ans = input(f"\nRetry Option {choice}? (Y/n) [Enter = Retry]: ").strip().lower()
    return ans in ("", "y", "yes")


def format_table(
    title: str,
    headers: list[str],
    rows: list[list[Any]],
    empty_msg: str = "No records yet.",
) -> str:
    """Build clean ASCII tables as reusable strings for both console display and file reports."""
    lines = [f"\n--- {title} ---"]
    if not rows:
        lines.append(f"  ({empty_msg})")
        return "\n".join(lines)

    str_rows = [[str(cell) for cell in row] for row in rows]
    widths = [
        max(len(headers[i]), max(len(r[i]) for r in str_rows))
        for i in range(len(headers))
    ]
    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    header_line = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"

    lines.extend([border, header_line, border])
    for row in str_rows:
        lines.append("| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |")
    lines.append(border)
    return "\n".join(lines)


def render_table(
    title: str,
    headers: list[str],
    rows: list[list[Any]],
    empty_msg: str = "No records yet.",
) -> None:
    """Print an ASCII table to the terminal."""
    print(format_table(title, headers, rows, empty_msg=empty_msg))


def build_lots_table(
    lots_by_id: dict[str, dict[str, Any]],
    allowed_statuses: tuple[str, ...] | None = None,
    title: str = "LOTS INVENTORY",
) -> str:
    rows: list[list[Any]] = []
    for lot in lots_by_id.values():
        status = str(lot.get("status", "-"))
        if allowed_statuses is not None and status not in allowed_statuses:
            continue
        serials = lot.get("serial_numbers", [])
        serial_display = ", ".join(serials) if serials else "-"
        rows.append([
            lot.get("lot_id", "-"),
            lot.get("item_id", "-"),
            lot.get("supplier_id", "INTERNAL"),
            lot.get("lot_number", lot.get("po_id", "-")),
            lot.get("qty", 0.0),
            status,
            serial_display,
        ])
    return format_table(
        title,
        ["Lot ID", "Item", "Supplier", "Batch / PO", "Qty", "Status", "Serials"],
        rows,
        empty_msg="No matching lots found.",
    )


def print_lots_table(
    lots_by_id: dict[str, dict[str, Any]],
    allowed_statuses: tuple[str, ...] | None = None,
    title: str = "LOTS INVENTORY",
) -> None:
    print(build_lots_table(lots_by_id, allowed_statuses=allowed_statuses, title=title))


def build_orders_table(orders_by_id: dict[str, dict[str, Any]]) -> str:
    rows = [
        [
            po.get("po_id", "-"),
            po.get("finished_item_id", po.get("item_id", "-")),
            po.get("qty_planned", "-"),
            po.get("qty_good", "-"),
            po.get("status", "-"),
        ]
        for po in orders_by_id.values()
    ]
    return format_table(
        "PRODUCTION ORDERS",
        ["Order ID", "Finished Item", "Planned Qty", "Good Qty", "Status"],
        rows,
    )


def print_orders_table(orders_by_id: dict[str, dict[str, Any]]) -> None:
    print(build_orders_table(orders_by_id))


def build_serials_table(serials_by_id: dict[str, dict[str, Any]]) -> str:
    rows = [
        [rec.get("serial_no", sn), rec.get("lot_id", "-")]
        for sn, rec in serials_by_id.items()
    ]
    return format_table(
        "SERIALIZED UNITS",
        ["Serial Number", "Finished Lot ID"],
        rows,
    )


def print_serials_table(serials_by_id: dict[str, dict[str, Any]]) -> None:
    print(build_serials_table(serials_by_id))


def build_shipments_table(shipments_by_id: dict[str, dict[str, Any]]) -> str:
    rows = [
        [
            sh.get("ship_id", "-"),
            sh.get("customer_id", "-"),
            sh.get("lot_id", "-"),
            sh.get("qty", 0.0),
            sh.get("serial_no", "-"),
        ]
        for sh in shipments_by_id.values()
    ]
    return format_table(
        "CUSTOMER SHIPMENTS",
        ["Shipment ID", "Customer ID", "Lot ID", "Qty", "Serial"],
        rows,
    )


def print_shipments_table(shipments_by_id: dict[str, dict[str, Any]]) -> None:
    print(build_shipments_table(shipments_by_id))


def build_genealogy_table(
    links: list[dict[str, Any]],
    title: str = "GENEALOGY RECORDS (PARENT -> CHILD)",
) -> str:
    rows = [
        [
            idx,
            link.get("type", "-").upper(),
            link.get("parent_lot_id", "-"),
            link.get("child_lot_id", "-"),
            link.get("qty", 0.0),
            link.get("po_id", "-"),
        ]
        for idx, link in enumerate(links, start=1)
    ]
    return format_table(
        title,
        ["#", "Operation", "Parent Lot", "Child Lot", "Qty", "PO Ref"],
        rows,
        empty_msg="No genealogy links recorded yet.",
    )


def print_genealogy_table(
    links: list[dict[str, Any]],
    title: str = "GENEALOGY RECORDS (PARENT -> CHILD)",
) -> None:
    print(build_genealogy_table(links, title=title))


def build_serial_check_table(serial_no: str, serials_by_id: dict[str, dict[str, Any]]) -> str:
    """Format serial validation diagnostics into a structured table."""
    valid = is_valid_serial(serial_no)
    parts = serial_no.split("-")
    if len(parts) == 4:
        prefix = "-".join(parts[:3])
        provided_digit = parts[3]
        expected_digit = str(calculate_check_digit(prefix))
        digit_status = (
            f"Match ({provided_digit})"
            if provided_digit == expected_digit
            else f"Mismatch (got {provided_digit}, expected {expected_digit})"
        )
    else:
        digit_status = "Invalid structure (expected PRODUCT-YYYYMMDD-NNNNNN-C)"

    reg_record = serials_by_id.get(serial_no)
    reg_status = f"Yes (Linked to {reg_record['lot_id']})" if reg_record else "Not registered in active state"

    rows = [
        ["Serial Number", serial_no],
        ["Format & Calendar Date", "Valid" if valid else "Invalid format or date"],
        ["Modulo-10 Check Digit", digit_status],
        ["System Registry", reg_status],
        ["Overall Result", "VALID" if valid else "INVALID"],
    ]
    return format_table("SERIAL VERIFICATION RESULT", ["Check", "Details"], rows)


def run_trace_and_recall(
    state: dict[str, Any],
    target_input: str,
    mode: str = "3",
) -> tuple[str, str]:
    """Compute trace/recall tables and return (resolved_lot_id, formatted_report_text)."""
    resolved_lot = resolve_lot_id_from_target(target_input, state["serials"])
    if resolved_lot not in state["lots"] and target_input not in state["serials"]:
        raise ValueError(f"Rejected (404 [Not Found]): '{target_input}' is not a known Lot ID or Serial No")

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

    sections: list[str] = []

    if mode in ("1", "3"):
        root_parents = [edge["parent_lot_id"] for edge in upstream]
        origin = root_parents[-1] if root_parents else resolved_lot
        origin_lot = state["lots"].get(origin, {})
        summary_rows = [
            ["Queried Target", f"{target_input} (Lot: {resolved_lot})"],
            ["Upstream Steps", len(upstream)],
            [
                "Earliest Traced Source",
                f"{origin} | Item: {origin_lot.get('item_id', '-')} | Supplier: {origin_lot.get('supplier_id', '-')}",
            ],
        ]
        sections.append(format_table("BACKWARD TRACE SUMMARY", ["Field", "Value"], summary_rows))
        sections.append(
            build_genealogy_table(
                upstream,
                title=f"BACKWARD TRACE PATH (UPSTREAM FROM {target_input})",
            )
        )

    if mode in ("2", "3"):
        downstream_rows = [
            [
                idx,
                lid,
                state["lots"].get(lid, {}).get("item_id", "-"),
                state["lots"].get(lid, {}).get("qty", "-"),
                state["lots"].get(lid, {}).get("status", "-"),
            ]
            for idx, lid in enumerate(downstream, start=1)
        ]
        sections.append(
            format_table(
                f"FORWARD TRACE (DOWNSTREAM FROM {resolved_lot})",
                ["Step", "Impacted Lot ID", "Item", "Remaining Qty", "Status"],
                downstream_rows,
            )
        )
        recall_rows = [
            ["Suspect Lot ID", report["suspect_lot_id"]],
            ["Impacted Lots", ", ".join(report["impacted_lots"]) or "-"],
            ["Affected Serials", ", ".join(report["affected_serials"]) or "-"],
            ["Qty Still in Stock (Hold)", report["qty_in_stock"]],
            ["Affected Shipments", ", ".join(s["ship_id"] for s in report["affected_shipments"]) or "-"],
            ["Affected Customers (Notify)", ", ".join(report["affected_customers"]) or "-"],
        ]
        sections.append(format_table("RECALL SCOPE REPORT", ["Metric", "Value"], recall_rows))

    return resolved_lot, "\n".join(sections)


def export_text_report(filename: str, title: str, body: str) -> Path:
    """Write a formatted plain-text audit or recall report into data/."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / filename
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = "\n".join([
        "=" * 70,
        f"  {PROJECT_NAME} — {title}",
        f"  Generated At: {timestamp}",
        "=" * 70,
    ])
    out_path.write_text(f"{header}\n{body}\n", encoding="utf-8")
    return out_path


def build_full_audit_report(state: dict[str, Any]) -> str:
    """Combine all 5 factory tables into one clean audit report."""
    return "\n".join([
        build_lots_table(state["lots"]),
        build_orders_table(state["production_orders"]),
        build_serials_table(state["serials"]),
        build_shipments_table(state["shipments"]),
        build_genealogy_table(state["genealogy_links"]),
    ])


def print_menu() -> None:
    print("\n" + "=" * 66)
    print(f"  {PROJECT_NAME} — Interactive Menu")
    print("=" * 66)
    print("  1. View All Factory & Genealogy Records [Dashboard]")
    print("  2. Receive New Raw Material Lot         [F-01 | R-03]")
    print("  3. Place or Release QA Hold             [F-08 | R-02]")
    print("  4. Split a Lot                          [F-04 | R-01]")
    print("  5. Merge Two Lots                       [F-04 | R-04]")
    print("  6. Consume Lot into Production Order    [F-03]")
    print("  7. Generate / Check Finished Serial     [F-02 | R-08]")
    print("  8. Ship Finished Lot to Customer        [F-05]")
    print("  9. Trace Backward / Forward & Recall    [F-06 | F-07]")
    print(" 10. Save / Load JSON File                [Persistence]")
    print(" 11. Generate & Export Text Report        [Recall / Audit]")
    print("  0. Exit")
    print("=" * 66)


def execute_option(choice: str, state: dict[str, Any]) -> dict[str, Any]:
    """Execute one menu operation; raises ValueError on invalid input or business rule violation."""
    match choice:
        case "1":
            print(build_full_audit_report(state))

        case "2":
            print_lots_table(state["lots"], title="HINT: EXISTING LOTS")
            item_id = read_id("Item ID (e.g., STEEL-01): ", default="STEEL-01")
            supplier_id = read_id("Supplier ID (e.g., SUP-A): ", default="SUP-A")
            lot_number = read_id("Supplier Batch/Lot No (e.g., BATCH-102): ")
            qty = read_float("Quantity [number only, e.g., 50]: ")

            existing_lots = list(state["lots"].values())
            new_lot = create_lot(existing_lots, item_id, supplier_id, lot_number, qty)
            state["lots"][new_lot["lot_id"]] = new_lot
            print(f"\n[SUCCESS] Received Raw Lot: {new_lot['lot_id']} ({new_lot['qty']} units)")
            print_lots_table({new_lot["lot_id"]: new_lot}, title="NEW LOT RECORD")

        case "3":
            print_lots_table(
                state["lots"],
                allowed_statuses=("available", "released", "hold"),
                title="HINT: ACTIVE LOTS FOR QA HOLD / RELEASE",
            )
            lot_id = read_id("Enter Lot ID from table above (e.g., LOT-001): ")
            lot = state["lots"].get(lot_id)
            if lot is None:
                raise ValueError(f"Rejected (404 [Not Found]): Lot '{lot_id}' does not exist")

            action = input("Type 'hold' or 'release': ").strip().lower()
            if action == "hold":
                reason = input("Hold reason (e.g., Surface scratch): ").strip()
                updated = place_hold(lot, reason)
                print(f"\n[SUCCESS] Placed QA Hold on {lot_id}")
                print_lots_table({lot_id: updated}, title="UPDATED LOT STATUS")
            elif action == "release":
                qa_ref = read_id("QA approval code (e.g., QA-PASS-2026): ")
                updated = release_lot(lot, qa_ref)
                print(f"\n[SUCCESS] Released {lot_id} (QA Ref: {qa_ref})")
                print_lots_table({lot_id: updated}, title="UPDATED LOT STATUS")
            else:
                raise ValueError(f"Rejected (422 [Invalid Input]): Expected 'hold' or 'release', got '{action}'")

        case "4":
            print_lots_table(
                state["lots"],
                allowed_statuses=("available", "released"),
                title="HINT: AVAILABLE LOTS TO SPLIT",
            )
            lot_id = read_id("Parent Lot ID to split (e.g., LOT-001): ")
            parent = state["lots"].get(lot_id)
            if parent is None:
                raise ValueError(f"Rejected (404 [Not Found]): Lot '{lot_id}' does not exist")

            raw_parts = input(f"Child quantities summing to {parent['qty']} (e.g., 60,40): ").strip()
            try:
                quantities = [float(x.strip()) for x in raw_parts.split(",") if x.strip()]
            except ValueError as exc:
                raise ValueError("Rejected (422 [Invalid Input]): Enter comma-separated numbers like 60,40") from exc

            children, links = split_lot(parent, quantities)
            for child in children:
                state["lots"][child["lot_id"]] = child
            state["genealogy_links"].extend(links)
            print(f"\n[SUCCESS] Split {lot_id} into {[c['lot_id'] for c in children]}")
            print_lots_table({c["lot_id"]: c for c in children}, title="CREATED CHILD LOTS")
            print_genealogy_table(links, title="NEW SPLIT GENEALOGY LINKS")

        case "5":
            print_lots_table(
                state["lots"],
                allowed_statuses=("available", "released"),
                title="HINT: AVAILABLE LOTS TO MERGE (SAME ITEM & SUPPLIER)",
            )
            id_a = read_id("First Lot ID (e.g., LOT-001-S2): ")
            id_b = read_id("Second Lot ID (e.g., LOT-002): ")
            new_id = read_id("New Merged Lot ID (e.g., LOT-004): ")

            lot_a = state["lots"].get(id_a)
            lot_b = state["lots"].get(id_b)
            if lot_a is None or lot_b is None:
                raise ValueError("Rejected (404 [Not Found]): One or both Lot IDs were not found")

            merged, links = merge_lots([lot_a, lot_b], new_id, lots_by_id=state["lots"])
            state["lots"][merged["lot_id"]] = merged
            state["genealogy_links"].extend(links)
            print(f"\n[SUCCESS] Merged {id_a} + {id_b} -> {merged['lot_id']}")
            print_lots_table({merged["lot_id"]: merged}, title="NEW MERGED LOT")
            print_genealogy_table(links, title="NEW MERGE GENEALOGY LINKS")

        case "6":
            print_lots_table(
                state["lots"],
                allowed_statuses=("available", "released"),
                title="HINT: AVAILABLE COMPONENT / FINISHED LOTS",
            )
            po_id = read_id("Production Order ID (e.g., PO-2026-01): ", default="PO-2026-01")
            comp_id = read_id("Component Lot ID to consume (e.g., LOT-001-S1): ")
            if comp_id not in state["lots"]:
                raise ValueError(f"Rejected (404 [Not Found]): Component lot '{comp_id}' does not exist")

            fin_id = read_id("Finished Lot ID to produce (e.g., FIN-501): ", default="FIN-501")
            fin_item = read_id("Finished Item ID (e.g., GEAR-X): ", default="GEAR-X")
            used_qty = read_float("Quantity to consume [number only, e.g., 40]: ")

            link = consume_lot(state["lots"], comp_id, fin_id, used_qty, po_id)

            if po_id not in state["production_orders"]:
                create_production_order(state["production_orders"], po_id, fin_item, used_qty)
            if state["production_orders"][po_id]["status"] == "planned":
                start_production_order(state["production_orders"], po_id)
            complete_production_order(state["production_orders"], po_id, used_qty)

            state["genealogy_links"].append(link)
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

            print(f"\n[SUCCESS] Consumed {used_qty} from {comp_id} into {fin_id} (PO: {po_id})")
            print_lots_table({fin_id: state["lots"][fin_id]}, title="FINISHED LOT READY")
            print_genealogy_table([link], title="NEW PRODUCTION GENEALOGY LINK")

        case "7":
            mode = input("Type 'create' to generate serial or 'check' to validate: ").strip().lower()
            if mode == "create":
                print_lots_table(
                    state["lots"],
                    allowed_statuses=("available", "released"),
                    title="HINT: AVAILABLE LOTS FOR SERIALIZATION",
                )
                if state["serials"]:
                    print_serials_table(state["serials"])
                fin_id = read_id("Finished Lot ID (e.g., FIN-501): ")
                prefix = read_id("Prefix (PRODUCT-YYYYMMDD-NNNNNN, e.g., GEARX-20261205-000001): ")
                record = create_serial_record(state["serials"], state["lots"], fin_id, prefix)
                check = record["serial_no"].split("-")[-1]
                print(f"\n[SUCCESS] Generated Valid Serial: {record['serial_no']} (check digit={check})")
                print_serials_table({record["serial_no"]: record})
            elif mode == "check":
                if state["serials"]:
                    print_serials_table(state["serials"])
                serial_no = read_id("Enter full serial to verify: ")
                print(build_serial_check_table(serial_no, state["serials"]))
            else:
                raise ValueError(f"Rejected (422 [Invalid Input]): Expected 'create' or 'check', got '{mode}'")

        case "8":
            print_lots_table(
                state["lots"],
                allowed_statuses=("available", "released"),
                title="HINT: SHIPPABLE LOTS IN STOCK",
            )
            ship_id = read_id("Shipment ID (e.g., SHIP-01): ", default="SHIP-01")
            customer_id = read_id("Customer ID (e.g., CUST-ACME): ", default="CUST-ACME")
            lot_id = read_id("Finished Lot ID to ship (e.g., FIN-501): ")
            if lot_id not in state["lots"]:
                raise ValueError(f"Rejected (404 [Not Found]): Lot '{lot_id}' does not exist")
            ship_qty = read_float("Ship Quantity [number only, e.g., 20]: ")

            record = create_shipment(state["shipments"], state["lots"], ship_id, customer_id, lot_id, ship_qty)
            print(f"\n[SUCCESS] Dispatched {ship_qty} units of {lot_id} to {customer_id}")
            print_shipments_table({ship_id: record})

        case "9":
            print_lots_table(state["lots"], title="HINT: LOTS & SERIALS IN SYSTEM")
            target_input = read_id("Enter Lot ID or Serial No (e.g., LOT-001, FIN-700, or serial): ")
            mode = input("View — [1] Backward  [2] Forward & Recall  [3] Both [Enter = Both]: ").strip() or "3"
            if mode not in ("1", "2", "3"):
                raise ValueError(f"Rejected (422 [Invalid Input]): Choose 1, 2, or 3 (got '{mode}')")

            resolved_lot, report_body = run_trace_and_recall(state, target_input, mode=mode)
            print(report_body)

            save_rep = input("\nExport this report to a text file? (y/N): ").strip().lower()
            if save_rep in ("y", "yes"):
                _, full_body = run_trace_and_recall(state, target_input, mode="3")
                out_path = export_text_report(
                    f"recall_report_{resolved_lot}.txt",
                    f"Trace & Recall Report ({resolved_lot})",
                    full_body,
                )
                print(f"[SUCCESS] Report saved to {out_path}")

        case "10":
            action = input("Type 'save' or 'load': ").strip().lower()
            if action == "save":
                saved = save_state(state, STATE_FILE)
                print(f"\n[SUCCESS] Saved full factory & genealogy state to {saved}")
            elif action == "load":
                state = ensure_state_keys(load_state(STATE_FILE))
                print(f"\n[SUCCESS] Loaded state from {STATE_FILE}")
                print_lots_table(state["lots"])
                print_genealogy_table(state["genealogy_links"])
            else:
                raise ValueError(f"Rejected (422 [Invalid Input]): Expected 'save' or 'load', got '{action}'")

        case "11":
            print("\nSelect Report Type:")
            print("  1. Trace & Recall Report (for a specific Lot ID or Serial)")
            print("  2. Full Factory Audit Report (all Lots, Orders, Serials, Shipments & Genealogy)")
            rep_choice = input("Choose report type (1 or 2): ").strip()

            if rep_choice == "1":
                print_lots_table(state["lots"], title="HINT: LOTS & SERIALS IN SYSTEM")
                target_input = read_id("Enter Lot ID or Serial No for Recall Report: ")
                resolved_lot, full_body = run_trace_and_recall(state, target_input, mode="3")
                out_path = export_text_report(
                    f"recall_report_{resolved_lot}.txt",
                    f"Trace & Recall Report ({resolved_lot})",
                    full_body,
                )
                print(full_body)
                print(f"\n[SUCCESS] Recall report exported to {out_path}")
            elif rep_choice == "2":
                audit_body = build_full_audit_report(state)
                out_path = export_text_report(
                    "factory_audit_report.txt",
                    "Full Factory & Genealogy Audit Report",
                    audit_body,
                )
                print(audit_body)
                print(f"\n[SUCCESS] Full audit report exported to {out_path}")
            else:
                raise ValueError(f"Rejected (422 [Invalid Input]): Expected 1 or 2, got '{rep_choice}'")

        case _:
            raise ValueError(f"Invalid menu option '{choice}'. Please choose a number from 0 to 11.")

    return state


def run_menu() -> None:
    state = build_initial_state()
    print("Loaded starter lot: LOT-001 (STEEL-01, SUP-A, BATCH-101, qty=100.0)")

    while True:
        print_menu()
        choice = input("Select an option (0-11): ").strip()

        if choice == "0":
            print("Exiting MFG-CP-03 menu.")
            break

        if choice not in {str(i) for i in range(1, 12)}:
            print(f"\n[INVALID OPTION] '{choice}' is not valid. Please enter 0 to 11.")
            pause()
            continue

        while True:
            try:
                state = execute_option(choice, state)
                pause()
                break
            except ValueError as err:
                print(f"\n[RULE VIOLATION CAUGHT] {err}")
                if not ask_retry(choice):
                    break
            except Exception as err:
                print(f"\n[ERROR] {err}")
                if not ask_retry(choice):
                    break


if __name__ == "__main__":
    run_menu()