"""Interactive CLI for MFG-CP-03: Production Traceability & Lot Genealogy."""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
import time
import uuid

from traceability.data.synthetic_generator import (
    format_valid_serial,
    generate_benchmark_dataset,
)
from traceability.holds.hold import place_lot_on_hold, release_lot_from_hold
from traceability.lots.lot import Lot, validate_unique_lot_number
from traceability.lots.lot_operations import (
    create_split_genealogy_links,
    split_lot,
)
from traceability.production.consumption import consume_lot
from traceability.production.production_order import ProductionOrder
from traceability.serials.check_digit import calculate_check_digit, validate_serial
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import LotShipmentLine, SerializedShipmentLine
from traceability.trace.backward import backward_trace, enforce_trace_sla
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLedger
from traceability.trace.recall import (
    calculate_recall_scope,
    calculate_recall_scope_by_lot_number,
)


class TraceabilityCLI:
    def __init__(self) -> None:
        self.lots: dict[str, Lot] = {}
        self.orders: dict[str, ProductionOrder] = {}
        self.serials: dict[str, Serial] = {}
        self.shipments: list[Shipment] = []
        self.ledger = GenealogyLedger()

    def print_menu(self) -> None:
        print("\n" + "=" * 50)
        print("  MFG-CP-03 | Production Traceability CLI")
        print("=" * 50)
        print("  1. Create Lot (F-01 / R-03)")
        print("  2. Split Lot (F-04 / R-01)")
        print("  3. Place / Release Hold (F-08 / R-02)")
        print("  4. Record Consumption (F-03 / R-02)")
        print("  5. Register Serial & Check Digit (F-02 / R-08)")
        print("  6. Create Shipment (F-05 / R-02)")
        print("  7. Backward & Forward Trace (F-06 / R-05)")
        print("  8. Recall Scope Report (F-07 / R-06)")
        print("  9. Run 12-Month SLA Benchmark (T-08 / R-07)")
        print(" 10. View Current State (Lots / Serials / Ledger)")
        print("  0. Exit")
        print("=" * 50)


    def create_lot(self) -> None:
        lot_id = input("Lot ID (leave blank for auto UUID): ").strip() or str(uuid.uuid4())
        item_id = input("Item ID (e.g. COMP-01): ").strip()
        lot_number = input("Lot Number (e.g. LOT-A): ").strip()
        qty = Decimal(input("Quantity (e.g. 100): ").strip())
        unit = input("Unit (default 'pcs'): ").strip() or "pcs"
        supplier_id = input("Supplier ID (e.g. SUP-1): ").strip()
        supplier_lot_no = input("Supplier Lot No (default same as Lot Number): ").strip() or lot_number

        lot = Lot(
            lot_id=lot_id,
            item_id=item_id,
            lot_number=lot_number,
            quantity=qty,
            unit=unit,
            received_at=datetime.now(timezone.utc),
            supplier_id=supplier_id,
            supplier_lot_no=supplier_lot_no,
        )
        validate_unique_lot_number(lot, self.lots.values())
        self.lots[lot.lot_id] = lot
        print(f"[OK] Created Lot: {lot.lot_id} ({lot.lot_number}, qty={lot.quantity}, status={lot.status})")

    def handle_split(self) -> None:
        parent_id = input("Parent Lot ID: ").strip()
        parent = self.lots[parent_id]
        raw_parts = input("Child quantities separated by commas (e.g. 60,40): ").strip()
        quantities = [Decimal(p.strip()) for p in raw_parts.split(",") if p.strip()]

        child_lots = [
            Lot(
                lot_id=str(uuid.uuid4()),
                item_id=parent.item_id,
                lot_number=f"{parent.lot_number}-S{idx}",
                quantity=qty,
                unit=parent.unit,
                received_at=datetime.now(timezone.utc),
                supplier_id=parent.supplier_id,
                supplier_lot_no=parent.supplier_lot_no,
            )
            for idx, qty in enumerate(quantities, start=1)
        ]

        created_children = split_lot(parent, child_lots)
        links = create_split_genealogy_links(parent, created_children)
        for link in links:
            self.ledger.append(link)
        for child in created_children:
            self.lots[child.lot_id] = child

        print(f"[OK] Split {parent.lot_number} into {len(created_children)} child lots:")
        for c in created_children:
            print(f"     - {c.lot_id} ({c.lot_number}, qty={c.quantity})")

    def handle_hold(self) -> None:
        action = input("Action ('hold' or 'release'): ").strip().lower()
        lot_id = input("Lot ID: ").strip()
        lot = self.lots[lot_id]

        if action == "hold":
            reason = input("Hold Reason: ").strip()
            record = place_lot_on_hold(lot, reason)
            print(f"[OK] Lot {lot_id} is now on HOLD. Record: {record}")
        elif action == "release":
            approval_ref = input("Quality Approval Ref (e.g. QA-2026-01): ").strip()
            record = release_lot_from_hold(lot, approval_ref)
            print(f"[OK] Lot {lot_id} RELEASED. Record: {record}")
        else:
            print("[!] Invalid action. Enter 'hold' or 'release'.")

    def handle_consumption(self) -> None:
        po_id = input("Production Order ID (e.g. PO-1): ").strip()
        if po_id not in self.orders:
            item_id = input("Finished Item ID for this PO (e.g. FG-01): ").strip()
            qty_planned = Decimal(input("Planned Qty (default 10): ").strip() or "10")
            self.orders[po_id] = ProductionOrder(
                po_id=po_id,
                item_id=item_id,
                qty_planned=qty_planned,
            )

        lot_id = input("Component Lot ID: ").strip()
        op_seq = int(input("Operation Seq (e.g. 10): ").strip())
        qty = Decimal(input("Quantity Used: ").strip())

        result = consume_lot(
            self.lots[lot_id],
            self.orders[po_id],
            op_seq,
            qty,
        )
        print(f"[OK] Recorded consumption: {result}")

    def handle_serial(self) -> None:
        mode = input("Enter 'manual' to type a serial or 'auto' to generate a valid one: ").strip().lower()
        item_id = input("Item ID (e.g. FG-01): ").strip()
        po_id = input("Production Order ID (e.g. PO-1): ").strip()

        if mode == "auto":
            prefix = input("4-char Product Code (e.g. PR01): ").strip() or "PR01"
            seq_num = int(input("Sequence Number (e.g. 1): ").strip() or "1")
            serial_no = format_valid_serial(prefix, datetime.now(timezone.utc), seq_num)
            print(f"Generated Serial: {serial_no}")
        else:
            serial_no = input("Serial No (PRODUCT-YYYYMMDD-NNNNNN-C): ").strip()
            print(f"Check-digit valid? {validate_serial(serial_no)}")

        serial = Serial(serial_no=serial_no, item_id=item_id, po_id=po_id)
        self.serials[serial.serial_no] = serial
        print(f"[OK] Registered Serial: {serial.serial_no}")

    def handle_shipment(self) -> None:
        ship_id = input("Shipment ID (e.g. SHIP-1): ").strip()
        customer_id = input("Customer ID (e.g. C1): ").strip()
        line_type = input("Line type ('serial' or 'lot'): ").strip().lower()

        if line_type == "serial":
            serial_no = input("Serial No: ").strip()
            line = SerializedShipmentLine(ship_id=ship_id, serial_no=serial_no, qty=Decimal("1"))
        else:
            lot_id = input("Lot ID: ").strip()
            qty = Decimal(input("Quantity: ").strip())
            line = LotShipmentLine(ship_id=ship_id, lot_id=lot_id, qty=qty)

        shipment = Shipment(ship_id=ship_id, customer_id=customer_id, ship_date=date.today(), lines=[line])
        self.shipments.append(shipment)
        print(f"[OK] Created Shipment {ship_id} for Customer {customer_id}.")

    def handle_trace(self) -> None:
        direction = input("Direction ('backward' or 'forward'): ").strip().lower()
        target = input("Target Serial No or Lot ID: ").strip()

        with enforce_trace_sla():
            if direction == "backward":
                result = backward_trace(target, self.ledger)
            else:
                result = forward_trace(target, self.ledger, self.shipments)
        print(f"[OK] {direction.title()} Trace Result:\n{result}")

    def handle_recall(self) -> None:
        mode = input("Lookup by ('lot_id' or 'lot_number'): ").strip().lower()
        target = input("Enter Lot ID or Lot Number: ").strip()

        with enforce_trace_sla():
            if mode == "lot_number":
                report = calculate_recall_scope_by_lot_number(target, self.lots, self.ledger, self.shipments)
            else:
                report = calculate_recall_scope(target, self.lots, self.ledger, self.shipments)
        print(f"[OK] Recall Scope Report:\n{report}")

    def handle_benchmark(self) -> None:
        count = int(input("Number of synthetic links (default 1000000): ").strip() or "1000000")
        print(f"Generating {count:,} links (seed=42)...")
        start = time.perf_counter()
        generate_benchmark_dataset(num_links=count, seed=42)
        elapsed = time.perf_counter() - start
        print(f"[OK] Benchmark completed in {elapsed:.2f}s (SLA limit: 300.0s).")

    def view_state(self) -> None:
        print(f"\nLots ({len(self.lots)}):")
        for lot in self.lots.values():
            print(f"  - {lot}")
        print(f"Serials ({len(self.serials)}): {list(self.serials.keys())}")
        print(f"Shipments ({len(self.shipments)}): {[s.ship_id for s in self.shipments]}")
        print(f"Genealogy Ledger Links: {len(self.ledger)}")

    # --- Main Loop ---------------------------------------------------------

    def run(self) -> None:
        while True:
            self.print_menu()
            choice = input("Select an option: ").strip()
            try:
                match choice:
                    case "1": self.create_lot()
                    case "2": self.handle_split()
                    case "3": self.handle_hold()
                    case "4": self.handle_consumption()
                    case "5": self.handle_serial()
                    case "6": self.handle_shipment()
                    case "7": self.handle_trace()
                    case "8": self.handle_recall()
                    case "9": self.handle_benchmark()
                    case "10": self.view_state()
                    case "0":
                        print("Exiting MFG-CP-03 CLI.")
                        break
                    case _:
                        print("[!] Invalid choice. Please enter 0-10.")
            except KeyError as exc:
                print(f"[NOT FOUND] Record does not exist: {exc}")
            except Exception as exc:
                print(f"[ERROR - {type(exc).__name__}] {exc}")


if __name__ == "__main__":
    TraceabilityCLI().run()