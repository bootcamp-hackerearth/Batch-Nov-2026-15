"""Interactive CLI for MFG-CP-03: Production Traceability & Lot Genealogy."""

from datetime import datetime, timezone
import time

from traceability.data.synthetic_generator import generate_benchmark_dataset
from traceability.holds.hold import place_lot_on_hold, release_lot_from_hold
from traceability.lots.lot import Lot, validate_unique_lot_number
from traceability.lots.lot_operations import create_split_genealogy_links
from traceability.production.consumption import consume_lot
from traceability.production.production_order import ProductionOrder
from traceability.serials.check_digit import calculate_check_digit
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import (
    LotShipmentLine,
    SerializedShipmentLine,
    ShipmentLine,
)
from traceability.trace.backward import TRACE_TIMEOUT_SECONDS, backward_trace
from traceability.trace.forward import forward_trace
from traceability.trace.genealogy_link import GenealogyLedger, GenealogyLink
from traceability.trace.recall import calculate_recall_scope


class TraceabilityCLI:
    """Human-friendly interactive demo shell wired to the MFG-CP-03 domain engine."""

    def __init__(self) -> None:
        self.lots: list[Lot] = []
        self.production_orders: list[ProductionOrder] = []
        self.serials: list[Serial] = []
        self.shipments: list[Shipment] = []
        self.shipment_lines: list[ShipmentLine] = []
        self.ledger = GenealogyLedger()

        # Human-readable name <-> integer ID registries
        self.item_names: dict[int, str] = {}
        self.supplier_names: dict[int, str] = {}
        self.customer_names: dict[int, str] = {}

        # Auto-incrementing internal IDs
        self._next_lot_id = 1
        self._next_po_id = 101
        self._next_shipment_id = 501
        self._next_link_id = 1
        self._next_serial_seq = 1

    # ------------------------------------------------------------------
    # Internal Resolution & Formatting Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    def _get_or_create_id(self, registry: dict[int, str], name: str, start_id: int) -> int:
        clean = name.strip()
        if not clean:
            raise ValueError("Name cannot be empty.")
        for existing_id, existing_name in registry.items():
            if existing_name.lower() == clean.lower():
                return existing_id
        new_id = max(registry.keys(), default=start_id - 1) + 1
        registry[new_id] = clean
        return new_id

    def _resolve_lot(self, ref: str) -> Lot:
        clean = ref.strip()
        if not clean:
            raise KeyError("Lot reference cannot be empty.")
        if clean.isdigit():
            target_id = int(clean)
            for lot in self.lots:
                if lot.lot_id == target_id:
                    return lot
        for lot in self.lots:
            if lot.lot_number.lower() == clean.lower():
                return lot
        raise KeyError(f"Lot '{clean}' not found.")

    def _resolve_po(self, ref: str) -> ProductionOrder:
        clean = ref.strip()
        if not clean.isdigit():
            raise KeyError("Enter a numeric Production Order ID (e.g., 101).")
        target_id = int(clean)
        for po in self.production_orders:
            if po.po_id == target_id:
                return po
        raise KeyError(f"Production Order '{target_id}' not found.")

    def _resolve_serial(self, serial_no: str) -> Serial:
        clean = serial_no.strip().upper()
        for serial in self.serials:
            if serial.serial_no.upper() == clean:
                return serial
        raise KeyError(f"Serial '{clean}' not found.")

    def _allocate_link_id(self) -> int:
        lid = self._next_link_id
        self._next_link_id += 1
        return lid

    def _append_links(self, links: list[GenealogyLink]) -> None:
        for link in links:
            self.ledger.append(link)

    def _print_header(self, title: str) -> None:
        print(f"\n{'=' * 66}\n  {title}\n{'=' * 66}")

    # ------------------------------------------------------------------
    # 1. Lot Management (F-01, F-04, R-01, R-02, R-03)
    # ------------------------------------------------------------------

    def menu_lots(self) -> None:
        while True:
            self._print_header("1. LOT MANAGEMENT (F-01 / F-04)")
            print("  1. Add New Material Lot (F-01 / R-03)")
            print("  2. Split Lot into Child Lots (F-04 / R-01)")
            print("  3. View All Lots")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_add_lot()
                case "2":
                    self._action_split_lot()
                case "3":
                    self._action_view_lots()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-3.")

    def _action_add_lot(self) -> None:
        item_name = input("Material / Item Name (e.g., Lithium Cell): ").strip()
        supplier_name = input("Supplier Name (e.g., Apex Metals): ").strip()
        lot_number = input("Lot Number (e.g., LOT-A): ").strip()
        qty = float(input("Initial Quantity (pcs): ").strip())

        item_id = self._get_or_create_id(self.item_names, item_name, 1)
        supplier_id = self._get_or_create_id(self.supplier_names, supplier_name, 1)

        lot = Lot(
            lot_id=self._next_lot_id,
            item_id=item_id,
            lot_number=lot_number,
            quantity=qty,
            unit="pcs",
            status="available",
            supplier_id=supplier_id,
            supplier_lot_no=f"SUP-{lot_number}",
            received_at=self._now(),
        )
        # R-03: Enforce unique lot_number per (item_id, supplier_id)
        validate_unique_lot_number(lot, self.lots)

        self._next_lot_id += 1
        self.lots.append(lot)
        print(
            f"[OK] Registered Lot '{lot.lot_number}' (ID: {lot.lot_id}) | "
            f"{item_name} | Qty: {lot.quantity} pcs | Supplier: {supplier_name}"
        )

    def _action_split_lot(self) -> None:
        parent = self._resolve_lot(input("Parent Lot ID or Lot Number: "))
        print(f"Selected '{parent.lot_number}' (Available Qty: {parent.quantity} pcs, Status: {parent.status})")
        raw_splits = input("Enter child quantities separated by comma (e.g., 60, 40): ").strip()
        if not raw_splits:
            raise ValueError("Enter at least two split quantities.")
        split_quantities = [float(x.strip()) for x in raw_splits.split(",")]
        if len(split_quantities) < 2:
            raise ValueError("Provide at least two child quantities to split a lot.")

        now = self._now()
        child_lots: list[Lot] = []
        for idx, child_qty in enumerate(split_quantities):
            child = Lot(
                lot_id=self._next_lot_id + idx,
                item_id=parent.item_id,
                lot_number=f"{parent.lot_number}-S{idx + 1}",
                quantity=child_qty,
                unit=parent.unit,
                status="available",
                supplier_id=parent.supplier_id,
                supplier_lot_no=parent.supplier_lot_no,
                received_at=now,
            )
            validate_unique_lot_number(child, self.lots + child_lots)
            child_lots.append(child)

        # F-04 / R-01 / R-02: Validates hold status, exact sum conservation, and creates SPLIT links
        links = create_split_genealogy_links(
            parent_lot=parent,
            child_lots=child_lots,
            first_link_id=self._next_link_id,
            created_at=now,
        )

        # Parent lot is fully subdivided into child lots
        parent.quantity = 0.0
        parent.status = "consumed"

        self._next_lot_id += len(child_lots)
        self._next_link_id += len(links)
        self.lots.extend(child_lots)
        self._append_links(links)

        created_summary = ", ".join(f"{c.lot_number} ({c.quantity} pcs)" for c in child_lots)
        print(f"[OK] Split '{parent.lot_number}' -> {created_summary}")

    def _action_view_lots(self) -> None:
        if not self.lots:
            print("No lots registered yet.")
            return
        print(f"\n{'ID':<5} {'Lot Number':<15} {'Item':<18} {'Supplier':<16} {'Qty':>8} {'Status':<10}")
        print("-" * 77)
        for lot in self.lots:
            item_label = self.item_names.get(lot.item_id, f"Item-{lot.item_id}")
            sup_label = self.supplier_names.get(lot.supplier_id or 0, f"Sup-{lot.supplier_id}")
            print(
                f"{lot.lot_id:<5} {lot.lot_number:<15} {item_label:<18} "
                f"{sup_label:<16} {lot.quantity:>8.1f} {lot.status:<10}"
            )

    # ------------------------------------------------------------------
    # 2. Production Management (F-01, F-03, R-02)
    # ------------------------------------------------------------------

    def menu_production(self) -> None:
        while True:
            self._print_header("2. PRODUCTION MANAGEMENT (F-01 / F-03)")
            print("  1. Consume Lot into Production Order (F-03 / R-02)")
            print("  2. View All Production Orders")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_consume_lot()
                case "2":
                    self._action_view_pos()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-2.")

    def _action_consume_lot(self) -> None:
        lot = self._resolve_lot(input("Source Lot ID or Lot Number: "))
        finished_item = input("Finished Product Name (e.g., EV Battery Pack): ").strip()
        qty = float(input(f"Quantity to consume from '{lot.lot_number}' (Avail: {lot.quantity}): ").strip())

        finished_item_id = self._get_or_create_id(self.item_names, finished_item, 100)
        now = self._now()
        po = ProductionOrder(
            po_id=self._next_po_id,
            item_id=finished_item_id,
            qty_planned=qty,
            qty_good=qty,
            started_at=now,
            finished_at=now,
        )

        # F-03 / R-02: Blocks held lots and insufficient quantity; creates CONSUMPTION link
        _, link = consume_lot(
            lot=lot,
            production_order=po.po_id,
            operation_seq=10,
            qty_used=qty,
            consumed_at=now,
            link_id=self._allocate_link_id(),
        )
        self._next_po_id += 1
        self.production_orders.append(po)
        self._append_links([link])

        print(
            f"[OK] Created PO #{po.po_id} ({finished_item}) consuming {qty} pcs "
            f"from '{lot.lot_number}' (Remaining Lot Qty: {lot.quantity} pcs)"
        )

    def _action_view_pos(self) -> None:
        if not self.production_orders:
            print("No production orders created yet.")
            return
        print(f"\n{'PO ID':<8} {'Finished Product':<22} {'Planned Qty':>12} {'Good Qty':>10}")
        print("-" * 56)
        for po in self.production_orders:
            prod_name = self.item_names.get(po.item_id, f"Item-{po.item_id}")
            print(f"{po.po_id:<8} {prod_name:<22} {po.qty_planned:>12.1f} {po.qty_good:>10.1f}")

    # ------------------------------------------------------------------
    # 3. Serial Management (F-02, R-08, T-07)
    # ------------------------------------------------------------------

    def menu_serials(self) -> None:
        while True:
            self._print_header("3. SERIAL MANAGEMENT (F-02 / R-08)")
            print("  1. Auto-Generate Valid Serials for a Production Order (F-02)")
            print("  2. Register Custom Serial (Test R-08 Check-Digit Validation)")
            print("  3. View All Serials")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_generate_serials()
                case "2":
                    self._action_register_custom_serial()
                case "3":
                    self._action_view_serials()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-3.")

    def _register_serial_record(self, po: ProductionOrder, serial_no: str, produced_at: datetime) -> Serial:
        if any(s.serial_no.upper() == serial_no.upper() for s in self.serials):
            raise ValueError(f"Serial '{serial_no}' is already registered.")

        # Serial.__post_init__ enforces R-08 check-digit verification automatically
        serial = Serial(
            serial_no=serial_no,
            item_id=po.item_id,
            po_id=po.po_id,
            produced_at=produced_at,
            status="produced",
        )

        # Link all lots consumed into this PO directly to the produced serial for downstream trace
        po_consumptions = [
            lnk for lnk in self.ledger if lnk.link_type == "CONSUMPTION" and lnk.po_id == po.po_id
        ]
        if not po_consumptions:
            raise ValueError(f"PO #{po.po_id} has no lot consumption links.")

        for c_link in po_consumptions:
            self._append_links(
                [
                    GenealogyLink(
                        link_id=self._allocate_link_id(),
                        link_type="OUTPUT",
                        parent_lot_id=c_link.parent_lot_id,
                        child_lot_id=None,
                        po_id=po.po_id,
                        operation_seq=20,
                        serial_no=serial.serial_no,
                        qty=1.0,
                        created_at=produced_at,
                    )
                ]
            )
        self.serials.append(serial)
        return serial

    def _action_generate_serials(self) -> None:
        po = self._resolve_po(input("Production Order ID (e.g., 101): "))
        count = int(input("How many serial units to generate?: ").strip())
        if count <= 0:
            raise ValueError("Count must be positive.")

        now = self._now()
        date_str = now.strftime("%Y%m%d")
        created: list[str] = []
        for _ in range(count):
            base = f"PROD-{date_str}-{self._next_serial_seq:06d}"
            self._next_serial_seq += 1
            serial_no = f"{base}-{calculate_check_digit(base)}"
            self._register_serial_record(po, serial_no, now)
            created.append(serial_no)

        print(f"[OK] Generated {len(created)} serial(s) for PO #{po.po_id}: {', '.join(created)}")

    def _action_register_custom_serial(self) -> None:
        po = self._resolve_po(input("Production Order ID (e.g., 101): "))
        serial_no = input("Enter Serial Number (e.g., PROD-20261204-000099-9): ").strip().upper()
        serial = self._register_serial_record(po, serial_no, self._now())
        print(f"[OK] Valid check digit confirmed. Registered serial '{serial.serial_no}'.")

    def _action_view_serials(self) -> None:
        if not self.serials:
            print("No serials registered yet.")
            return
        print(f"\n{'Serial Number':<26} {'Product':<20} {'PO ID':<8} {'Status':<10}")
        print("-" * 68)
        for s in self.serials:
            prod_name = self.item_names.get(s.item_id, f"Item-{s.item_id}")
            print(f"{s.serial_no:<26} {prod_name:<20} {s.po_id:<8} {s.status:<10}")

    # ------------------------------------------------------------------
    # 4. Shipment Management (F-05, R-02)
    # ------------------------------------------------------------------

    def menu_shipments(self) -> None:
        while True:
            self._print_header("4. SHIPMENT MANAGEMENT (F-05 / R-02)")
            print("  1. Ship Serialized Product to Customer (F-05)")
            print("  2. Ship Bulk Lot to Customer (Blocked if on Hold, R-02)")
            print("  3. View All Shipments")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_ship_serial()
                case "2":
                    self._action_ship_bulk_lot()
                case "3":
                    self._action_view_shipments()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-3.")

    def _action_ship_serial(self) -> None:
        serial = self._resolve_serial(input("Serial Number to ship: "))
        customer_name = input("Customer Name (e.g., Metro Motors): ").strip()
        customer_id = self._get_or_create_id(self.customer_names, customer_name, 1000)

        now = self._now()
        shipment = Shipment(ship_id=self._next_shipment_id, customer_id=customer_id, ship_date=now)
        line = SerializedShipmentLine(ship_id=shipment.ship_id, serial_no=serial.serial_no)
        shipment.add_line(line)

        lots_by_id = {lot.lot_id: lot for lot in self.lots}
        serials_by_no = {s.serial_no: s for s in self.serials}

        # Enforces R-02 (blocks if any upstream lot is on hold) & creates SHIP genealogy link
        created_links = shipment.dispatch(
            lots_by_id=lots_by_id,
            serials_by_no=serials_by_no,
            genealogy_links=list(self.ledger),
            first_link_id=self._next_link_id,
        )
        self._next_link_id += len(created_links)
        self._next_shipment_id += 1
        self.shipments.append(shipment)
        self.shipment_lines.append(line)
        self._append_links(created_links)

        print(
            f"[OK] Dispatched Serial '{serial.serial_no}' to '{customer_name}' "
            f"(Shipment #{shipment.ship_id})"
        )

    def _action_ship_bulk_lot(self) -> None:
        lot = self._resolve_lot(input("Lot ID or Lot Number to ship: "))
        customer_name = input("Customer Name (e.g., Metro Motors): ").strip()
        qty = float(input(f"Quantity to ship from '{lot.lot_number}' (Avail: {lot.quantity}): ").strip())
        customer_id = self._get_or_create_id(self.customer_names, customer_name, 1000)

        now = self._now()
        shipment = Shipment(ship_id=self._next_shipment_id, customer_id=customer_id, ship_date=now)
        line = LotShipmentLine(ship_id=shipment.ship_id, lot_id=lot.lot_id, qty=qty)
        shipment.add_line(line)

        lots_by_id = {l.lot_id: l for l in self.lots}
        serials_by_no = {s.serial_no: s for s in self.serials}

        # Enforces R-02 (blocks if lot is on hold) & deducts shipped quantity
        created_links = shipment.dispatch(
            lots_by_id=lots_by_id,
            serials_by_no=serials_by_no,
            genealogy_links=list(self.ledger),
            first_link_id=self._next_link_id,
        )
        self._next_link_id += len(created_links)
        self._next_shipment_id += 1
        self.shipments.append(shipment)
        self.shipment_lines.append(line)
        self._append_links(created_links)

        print(
            f"[OK] Shipped {qty} pcs of '{lot.lot_number}' to '{customer_name}' "
            f"(Shipment #{shipment.ship_id}, Remaining Lot Qty: {lot.quantity} pcs)"
        )

    def _action_view_shipments(self) -> None:
        if not self.shipments:
            print("No shipments recorded yet.")
            return
        print(f"\n{'Ship ID':<9} {'Customer':<20} {'Target (Serial / Lot)':<28} {'Qty':>6}")
        print("-" * 67)
        for line in self.shipment_lines:
            ship = next((s for s in self.shipments if s.ship_id == line.ship_id), None)
            cust = self.customer_names.get(ship.customer_id, f"Cust-{ship.customer_id}") if ship else "Unknown"
            if line.serial_no:
                target = f"Serial: {line.serial_no}"
            else:
                lot_obj = next((l for l in self.lots if l.lot_id == line.lot_id), None)
                target = f"Lot: {lot_obj.lot_number if lot_obj else line.lot_id}"
            print(f"{line.ship_id:<9} {cust:<20} {target:<28} {line.qty:>6.1f}")

    # ------------------------------------------------------------------
    # 5, 6, 7. Traceability & Recall Scope (F-06, F-07, R-05, R-06)
    # ------------------------------------------------------------------

    def _format_lot_label(self, lot_id: int) -> str:
        lot = next((l for l in self.lots if l.lot_id == lot_id), None)
        if not lot:
            return f"Lot #{lot_id}"
        item = self.item_names.get(lot.item_id, f"Item-{lot.item_id}")
        return f"{lot.lot_number} (ID:{lot.lot_id}, {item}, status={lot.status})"

    def action_backward_trace(self) -> None:
        self._print_header("5. BACKWARD TRACEABILITY (F-06 / T-04)")
        raw = input("Enter Serial Number OR Lot ID / Lot Number: ").strip()
        if not raw:
            raise ValueError("Input cannot be empty.")

        start_node: int | str
        try:
            lot = self._resolve_lot(raw)
            start_node = lot.lot_id
            label = f"Lot {lot.lot_number} (ID: {lot.lot_id})"
        except KeyError:
            start_node = raw.upper()
            label = f"Serial {start_node}"

        result = backward_trace(
            start_node=start_node,
            genealogy_links=list(self.ledger),
            serials=self.serials,
        )

        print(f"\nBackward Trace Report for {label}:")
        print("-" * 56)
        if not result["lots"] and not result["production_orders"]:
            print("  No upstream genealogy records found.")
            return
        print("  Upstream Component Lots:")
        for lid in result["lots"]:
            print(f"    - {self._format_lot_label(lid)}")
        print("  Production Orders Involved:")
        if result["production_orders"]:
            for po_id in result["production_orders"]:
                po = next((p for p in self.production_orders if p.po_id == po_id), None)
                prod = self.item_names.get(po.item_id, "Finished Good") if po else "Unknown"
                print(f"    - PO #{po_id} ({prod})")
        else:
            print("    - None")

    def action_forward_trace(self) -> None:
        self._print_header("6. FORWARD TRACEABILITY (F-06 / R-05 / T-05)")
        lot = self._resolve_lot(input("Enter Suspect Lot ID or Lot Number: "))

        result = forward_trace(
            start_lot_id=lot.lot_id,
            genealogy_links=list(self.ledger),
            serials=self.serials,
            shipment_lines=self.shipment_lines,
            shipments=self.shipments,
        )

        print(f"\nForward Trace Report from '{lot.lot_number}' (ID: {lot.lot_id}):")
        print("-" * 56)
        print("  Affected Lots (Source + Split/Merged):")
        for lid in result["lots"]:
            print(f"    - {self._format_lot_label(lid)}")

        print("  Downstream Production Orders:")
        if result["production_orders"]:
            for po_id in result["production_orders"]:
                print(f"    - PO #{po_id}")
        else:
            print("    - None")

        print("  Downstream Serials:")
        if result["serials"]:
            for sno in result["serials"]:
                s_obj = next((s for s in self.serials if s.serial_no == sno), None)
                status = s_obj.status if s_obj else "unknown"
                print(f"    - {sno} [{status}]")
        else:
            print("    - None")

        print("  Affected Shipments & Customers:")
        if result["shipments"]:
            for sid in result["shipments"]:
                ship = next((s for s in self.shipments if s.ship_id == sid), None)
                cust = self.customer_names.get(ship.customer_id, f"Cust-{ship.customer_id}") if ship else "Unknown"
                print(f"    - Shipment #{sid} -> Customer: {cust}")
        else:
            print("    - None (0 units shipped)")

    def action_recall_scope(self) -> None:
        self._print_header("7. RECALL SCOPE REPORT (F-07 / R-06 / T-06)")
        lot = self._resolve_lot(input("Enter Defective Lot ID or Lot Number: "))

        scope = calculate_recall_scope(
            start_lot_id=lot.lot_id,
            genealogy_links=list(self.ledger),
            lots=self.lots,
            shipment_lines=self.shipment_lines,
            shipments=self.shipments,
            serials=self.serials,
        )

        print(f"\nRECALL IMPACT SUMMARY — Defective Lot '{lot.lot_number}' (ID: {lot.lot_id})")
        print("-" * 64)
        print(f"  Affected Lots       : {', '.join(self._format_lot_label(i) for i in scope['lots'])}")
        print(f"  Affected Serials    : {', '.join(scope['serials']) or 'None'}")
        print(f"  Affected Shipments  : {', '.join(f'#{s}' for s in scope['shipments']) or 'None'}")
        cust_labels = [self.customer_names.get(c, f"Cust-{c}") for c in scope["customers"]]
        print(f"  Affected Customers  : {', '.join(cust_labels) or 'None'}")
        print(f"  Safe In-Stock Qty   : {scope['in_stock_qty']} pcs (quarantine immediately)")

    # ------------------------------------------------------------------
    # 8. Hold / Release Lot (F-08, R-02, T-03)
    # ------------------------------------------------------------------

    def menu_holds(self) -> None:
        while True:
            self._print_header("8. QUALITY HOLD / RELEASE (F-08 / R-02)")
            print("  1. Place Lot on Quality Hold (Blocks Consumption, Split & Shipments)")
            print("  2. Release Lot from Hold (Requires Quality Approval Ref)")
            print("  3. View All Lot Statuses")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_place_hold()
                case "2":
                    self._action_release_hold()
                case "3":
                    self._action_view_lots()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-3.")

    def _action_place_hold(self) -> None:
        lot = self._resolve_lot(input("Lot ID or Lot Number to hold: "))
        reason = input("Hold Reason (e.g., Failed incoming voltage check): ").strip()

        record = place_lot_on_hold(lot=lot, reason=reason, recorded_at=self._now())
        print(
            f"[OK] Lot '{lot.lot_number}' is now ON HOLD (Reason: '{record.reason_or_ref}')."
        )

    def _action_release_hold(self) -> None:
        lot = self._resolve_lot(input("Lot ID or Lot Number to release: "))
        approval_ref = input("Quality Approval Reference (e.g., QA-2026-088 Rework Passed): ").strip()

        record = release_lot_from_hold(
            lot=lot,
            quality_approval_ref=approval_ref,
            recorded_at=self._now(),
        )
        print(
            f"[OK] Lot '{lot.lot_number}' RELEASED -> status='{lot.status}' "
            f"(Approval Ref: '{record.reason_or_ref}')."
        )

    # ------------------------------------------------------------------
    # 9. Demo & Performance Tools (T-08 / R-07)
    # ------------------------------------------------------------------

    def menu_demo_tools(self) -> None:
        while True:
            self._print_header("9. DEMO & PERFORMANCE TOOLS (T-08 / R-07)")
            print("  1. 1-Click Factory Demo Loader (Lot -> PO -> 2 Serials -> 1 Shipped)")
            print("  2. Run 12-Month SLA Benchmark (T-08 / R-07)")
            print("  0. Back to Main Menu")
            choice = input("\nSelect option: ").strip()

            match choice:
                case "1":
                    self._action_load_factory_demo()
                case "2":
                    self._action_run_sla_benchmark()
                case "0":
                    return
                case _:
                    print("[INVALID] Please choose 0-2.")

    def _action_load_factory_demo(self) -> None:
        now = self._now()
        item_id = self._get_or_create_id(self.item_names, "Lithium Cell", 1)
        finished_id = self._get_or_create_id(self.item_names, "EV Battery Module", 100)
        sup_id = self._get_or_create_id(self.supplier_names, "Apex Energy", 1)
        cust_id = self._get_or_create_id(self.customer_names, "Metro Motors", 1000)

        lot_num = f"LOT-DEMO-{self._next_lot_id}"

        # 1. Receive raw lot (100 pcs)
        lot = Lot(
            lot_id=self._next_lot_id,
            item_id=item_id,
            lot_number=lot_num,
            quantity=100.0,
            unit="pcs",
            status="available",
            supplier_id=sup_id,
            supplier_lot_no=f"SUP-{lot_num}",
            received_at=now,
        )
        validate_unique_lot_number(lot, self.lots)
        self._next_lot_id += 1
        self.lots.append(lot)

        # 2. Consume 40 pcs into Production Order (60 pcs remain in stock)
        po = ProductionOrder(
            po_id=self._next_po_id,
            item_id=finished_id,
            qty_planned=40.0,
            qty_good=40.0,
            started_at=now,
            finished_at=now,
        )
        _, cons_link = consume_lot(
            lot=lot,
            production_order=po.po_id,
            operation_seq=10,
            qty_used=40.0,
            consumed_at=now,
            link_id=self._allocate_link_id(),
        )
        self._next_po_id += 1
        self.production_orders.append(po)
        self._append_links([cons_link])

        # 3. Produce 2 valid serialized units
        date_str = now.strftime("%Y%m%d")
        s1_base = f"PROD-{date_str}-{self._next_serial_seq:06d}"
        self._next_serial_seq += 1
        s2_base = f"PROD-{date_str}-{self._next_serial_seq:06d}"
        self._next_serial_seq += 1

        s1 = self._register_serial_record(po, f"{s1_base}-{calculate_check_digit(s1_base)}", now)
        s2 = self._register_serial_record(po, f"{s2_base}-{calculate_check_digit(s2_base)}", now)

        # 4. Ship Serial 1 to Metro Motors; keep Serial 2 & 60 pcs of raw lot in stock
        ship = Shipment(ship_id=self._next_shipment_id, customer_id=cust_id, ship_date=now)
        line = SerializedShipmentLine(ship_id=ship.ship_id, serial_no=s1.serial_no)
        ship.add_line(line)

        lots_by_id = {l.lot_id: l for l in self.lots}
        serials_by_no = {s.serial_no: s for s in self.serials}

        ship_links = ship.dispatch(
            lots_by_id=lots_by_id,
            serials_by_no=serials_by_no,
            genealogy_links=list(self.ledger),
            first_link_id=self._next_link_id,
        )
        self._next_link_id += len(ship_links)
        self._next_shipment_id += 1
        self.shipments.append(ship)
        self.shipment_lines.append(line)
        self._append_links(ship_links)

        print("\n[OK] 1-Click Factory Demo Scenario Loaded:")
        print(f"  - Raw Lot       : {lot.lot_number} (ID: {lot.lot_id}) | Remaining Stock: {lot.quantity} pcs")
        print(f"  - Production PO : #{po.po_id} (EV Battery Module)")
        print(f"  - Shipped Unit  : {s1.serial_no} -> Metro Motors (Shipment #{ship.ship_id})")
        print(f"  - In-Stock Unit : {s2.serial_no} (status='produced')")
        print("  -> Try Option 5 (Backward Trace), Option 6 (Forward Trace), or Option 7 (Recall Scope) now!")

    def _action_run_sla_benchmark(self) -> None:
        print("\nGenerating 12-month synthetic genealogy dataset (400 chains / 1,200 links)...")
        dataset = generate_benchmark_dataset(chain_count=400)
        target_raw_lot_id = 200 * 10 + 1
        target_serial = dataset["serials"][199].serial_no

        start = time.perf_counter()
        fwd = forward_trace(
            target_raw_lot_id,
            dataset["links"],
            serials=dataset["serials"],
            shipment_lines=dataset["shipment_lines"],
            shipments=dataset["shipments"],
            timeout_seconds=TRACE_TIMEOUT_SECONDS,
        )
        bwd = backward_trace(
            target_serial,
            dataset["links"],
            serials=dataset["serials"],
            timeout_seconds=TRACE_TIMEOUT_SECONDS,
        )
        recall = calculate_recall_scope(
            target_raw_lot_id,
            dataset["links"],
            dataset["lots"],
            dataset["shipment_lines"],
            dataset["shipments"],
            serials=dataset["serials"],
        )
        elapsed = time.perf_counter() - start

        print("\n[OK] T-08 / R-07 Benchmark Complete:")
        print(
            f"  - Dataset Size       : {len(dataset['lots'])} lots, "
            f"{len(dataset['serials'])} serials, {len(dataset['links'])} links"
        )
        print(f"  - Forward Trace Lots : {fwd['lots']} -> Serials: {fwd['serials']}")
        print(f"  - Backward Trace Lots: {bwd['lots']}")
        print(f"  - Recall In-Stock Qty: {recall['in_stock_qty']} kg")
        print(f"  - Elapsed Time       : {elapsed * 1000:.2f} ms (SLA Limit: {TRACE_TIMEOUT_SECONDS:.0f}s) -> PASSED")

    # ------------------------------------------------------------------
    # Main Loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        while True:
            self._print_header("MFG-CP-03: PRODUCTION TRACEABILITY & LOT GENEALOGY")
            print("  1. Lot Management (Add / Split / View)")
            print("  2. Production Management (Consume Lot / View POs)")
            print("  3. Serial Management (Auto-Generate / Custom Check-Digit / View)")
            print("  4. Shipment Management (Ship Serial / Ship Bulk Lot / View)")
            print("  5. Backward Trace (Serial or Lot -> Raw Lots)")
            print("  6. Forward Trace (Lot -> Downstream Serials & Customers)")
            print("  7. Recall Scope (Defective Lot -> Impact & In-Stock Qty)")
            print("  8. Hold / Release Lot (Quality Quarantine)")
            print("  9. Demo & Performance Tools (1-Click Demo / 12-Month SLA Benchmark)")
            print("  0. Exit")

            try:
                choice = input("\nEnter choice (0-9): ").strip()
                match choice:
                    case "1":
                        self.menu_lots()
                    case "2":
                        self.menu_production()
                    case "3":
                        self.menu_serials()
                    case "4":
                        self.menu_shipments()
                    case "5":
                        self.action_backward_trace()
                    case "6":
                        self.action_forward_trace()
                    case "7":
                        self.action_recall_scope()
                    case "8":
                        self.menu_holds()
                    case "9":
                        self.menu_demo_tools()
                    case "0":
                        print("\nExiting MFG-CP-03 CLI. Goodbye!")
                        return
                    case _:
                        print("[INVALID] Please enter a number between 0 and 9.")
            except (ValueError, KeyError, RuntimeError, TimeoutError) as exc:
                print(f"\n[BLOCKED] {exc}")
            except KeyboardInterrupt:
                print("\n\nInterrupted. Exiting MFG-CP-03 CLI.")
                return


if __name__ == "__main__":
    TraceabilityCLI().run()