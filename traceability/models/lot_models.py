# MFG-CP-03 OOP Domain Hierarchy: Abstraction, Encapsulation, Inheritance, Polymorphism
from abc import ABC, abstractmethod


class BaseLot(ABC):
    """Abstract base blueprint shared by all factory lots."""

    def __init__(self, lot_id, item_id, qty):
        self.lot_id = lot_id
        self.item_id = item_id
        self._qty = 0.0
        self.qty = qty  # calls @qty.setter to validate initial quantity
        self.status = "available"

    @property
    def qty(self):
        return self._qty

    @qty.setter
    def qty(self, value):
        if value < 0:
            raise ValueError("Rejected (422): Lot quantity cannot be negative")
        self._qty = float(value)

    def place_hold(self, reason):
        if not reason or not reason.strip():
            raise ValueError("Rejected (422): Hold reason is required")
        self.status = "hold"

    def release(self, qa_ref):
        if self.status != "hold" or not qa_ref.strip():
            raise ValueError("Rejected (422): Valid hold state and QA ref required")
        self.status = "released"

    @abstractmethod
    def describe(self):
        """Every lot subclass must provide its own summary format."""
        pass

    def __str__(self):
        return self.describe()


class RawMaterialLot(BaseLot):
    """Incoming supplier raw material batch (F-01)."""

    def __init__(self, lot_id, item_id, qty, supplier_id, batch_no):
        super().__init__(lot_id, item_id, qty)
        self.supplier_id = supplier_id
        self.batch_no = batch_no

    def describe(self):
        return (
            f"[RAW] {self.lot_id} | {self.item_id} | Supplier: {self.supplier_id} "
            f"| Batch: {self.batch_no} | Qty: {self.qty} | Status: {self.status}"
        )


class FinishedSerialLot(BaseLot):
    """Manufactured finished goods lot with serialized units (F-02)."""

    def __init__(self, lot_id, item_id, qty, po_id, serial_numbers):
        super().__init__(lot_id, item_id, qty)
        self.po_id = po_id
        self.serial_numbers = list(serial_numbers)

    def describe(self):
        return (
            f"[FINISHED] {self.lot_id} | {self.item_id} | PO: {self.po_id} "
            f"| Serials: {len(self.serial_numbers)} | Qty: {self.qty} | Status: {self.status}"
        )


if __name__ == "__main__":
    raw_lot = RawMaterialLot("LOT-001", "STEEL-01", 100.0, "SUP-A", "BATCH-101")
    fin_lot = FinishedSerialLot(
        "FIN-501", "GEAR-X", 2.0, "PO-2026-01",
        ["GEARX-20261203-000001-4", "GEARX-20261203-000002-5"],
    )

    raw_lot.qty = 60.0  # encapsulated update after consuming 40.0
    fin_lot.place_hold("Dimension check")
    fin_lot.release("QA-OK-09")

    # Polymorphism: same describe() call works across both subclasses
    for lot in (raw_lot, fin_lot):
        print(lot.describe())