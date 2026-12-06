# MFG-CP-03 OOP Domain Hierarchy: Abstraction, Encapsulation, Inheritance, Polymorphism
from abc import ABC, abstractmethod
from pathlib import Path
import sys

try:
    from traceability.errors import HoldConflictError, ValidationError
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from errors import HoldConflictError, ValidationError  # type: ignore[no-redef]


class BaseLot(ABC):
    """Abstract base blueprint shared by all factory lots."""

    def __init__(self, lot_id: str, item_id: str, qty: float) -> None:
        self.lot_id: str = lot_id
        self.item_id: str = item_id
        self._qty: float = 0.0
        self.qty = qty  # calls @qty.setter to validate initial quantity
        self.status: str = "available"

    @property
    def qty(self) -> float:
        return self._qty

    @qty.setter
    def qty(self, value: float) -> None:
        if value < 0:
            raise ValidationError("Rejected (422): Lot quantity cannot be negative")
        self._qty = float(value)

    def place_hold(self, reason: str) -> None:
        if self.status == "consumed":
            raise ValidationError("Rejected (422): Cannot hold an already consumed lot")
        if not reason or not reason.strip():
            raise ValidationError("Rejected (422): Hold reason is required")
        self.status = "hold"

    def release(self, qa_ref: str) -> None:
        if self.status != "hold":
            raise HoldConflictError(f"Rejected (409): Lot {self.lot_id} is not on hold")
        if not qa_ref or not qa_ref.strip():
            raise ValidationError("Rejected (422): Valid QA approval reference required")
        self.status = "released"

    @abstractmethod
    def describe(self) -> str:
        """Every lot subclass must provide its own summary format."""
        pass

    def __str__(self) -> str:
        return self.describe()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BaseLot):
            return NotImplemented
        return self.lot_id == other.lot_id


class RawMaterialLot(BaseLot):
    """Incoming supplier raw material batch (F-01)."""

    def __init__(
        self,
        lot_id: str,
        item_id: str,
        qty: float,
        supplier_id: str,
        batch_no: str,
    ) -> None:
        super().__init__(lot_id, item_id, qty)
        self.supplier_id: str = supplier_id
        self.batch_no: str = batch_no

    def describe(self) -> str:
        return (
            f"[RAW] {self.lot_id} | {self.item_id} | Supplier: {self.supplier_id} "
            f"| Batch: {self.batch_no} | Qty: {self.qty} | Status: {self.status}"
        )


class FinishedSerialLot(BaseLot):
    """Manufactured finished goods lot with serialized units (F-02)."""

    def __init__(
        self,
        lot_id: str,
        item_id: str,
        qty: float,
        po_id: str,
        serial_numbers: list[str],
    ) -> None:
        super().__init__(lot_id, item_id, qty)
        self.po_id: str = po_id
        self.serial_numbers: list[str] = list(serial_numbers)

    def __len__(self) -> int:
        return len(self.serial_numbers)

    def describe(self) -> str:
        return (
            f"[FINISHED] {self.lot_id} | {self.item_id} | PO: {self.po_id} "
            f"| Serials: {len(self)} | Qty: {self.qty} | Status: {self.status}"
        )


if __name__ == "__main__":
    raw_lot = RawMaterialLot("LOT-001", "STEEL-01", 100.0, "SUP-A", "BATCH-101")
    fin_lot = FinishedSerialLot(
        "FIN-501",
        "GEAR-X",
        2.0,
        "PO-2026-01",
        ["GEARX-20261203-000001-4", "GEARX-20261203-000002-5"],
    )

    raw_lot.qty = 60.0  # encapsulated update after consuming 40.0
    fin_lot.place_hold("Dimension check")
    fin_lot.release("QA-OK-09")

    # Polymorphism + dunder methods (__str__, __len__, __eq__)
    for lot in (raw_lot, fin_lot):
        print(lot)
    print("Finished serial count (__len__):", len(fin_lot))
    print("Same lot check (__eq__):", raw_lot == RawMaterialLot("LOT-001", "STEEL-01", 60.0, "SUP-A", "BATCH-101"))