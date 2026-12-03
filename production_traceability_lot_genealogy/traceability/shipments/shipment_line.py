"""Shipment line models with inheritance and method overriding for F-05."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from traceability.lots.lot import Lot
from traceability.serials.serial import Serial
from traceability.trace.genealogy_link import GenealogyLink


@dataclass
class ShipmentLine:
    """Base model representing an item or lot included in a shipment."""

    ship_id: int
    serial_no: Optional[str] = None
    lot_id: Optional[int] = None
    qty: float = 1.0

    def __post_init__(self):
        """Validate common shipment line attributes."""
        if self.ship_id <= 0:
            raise ValueError("Shipment ID must be positive")

        if self.qty <= 0:
            raise ValueError("Shipment quantity must be positive")

        has_serial = self.serial_no is not None and bool(self.serial_no.strip())
        has_lot = self.lot_id is not None

        if not has_serial and not has_lot:
            raise ValueError("Shipment line must specify either a serial_no or a lot_id")

        if self.lot_id is not None and self.lot_id <= 0:
            raise ValueError("Lot ID must be positive")

    def validate_dispatch(
        self,
        lots_by_id: dict[int, Lot],
        serials_by_no: dict[str, Serial],
        genealogy_links: list[GenealogyLink],
    ) -> None:
        """Validate line dispatch rules against lots, serials, and genealogy."""
        if self.lot_id is not None:
            if self.lot_id not in lots_by_id:
                raise ValueError(f"Unknown lot ID: {self.lot_id}")
            lot = lots_by_id[self.lot_id]
            if lot.status.lower() == "hold":
                raise ValueError(f"Lot {self.lot_id} is on hold and cannot be shipped")
            if lot.quantity < self.qty:
                raise ValueError(f"Insufficient quantity in lot {self.lot_id}")

    def to_genealogy_link(self, link_id: int, created_at: datetime) -> GenealogyLink:
        """Convert this shipment line into an append-only SHIP genealogy link."""
        if link_id <= 0:
            raise ValueError("Link ID must be positive")
        if not isinstance(created_at, datetime):
            raise TypeError("created_at must be a datetime object")

        return GenealogyLink(
            link_id=link_id,
            link_type="SHIP",
            parent_lot_id=self.lot_id,
            child_lot_id=None,
            po_id=None,
            operation_seq=0,
            serial_no=self.serial_no,
            qty=self.qty,
            created_at=created_at,
        )


@dataclass
class SerializedShipmentLine(ShipmentLine):
    """Specialized shipment line for serialized finished goods (F-05)."""

    def __init__(self, ship_id: int, serial_no: str, lot_id: Optional[int] = None):
        super().__init__(ship_id=ship_id, serial_no=serial_no, lot_id=lot_id, qty=1.0)
        if not self.serial_no or not self.serial_no.strip():
            raise ValueError("Serial number cannot be empty")

    def validate_dispatch(
        self,
        lots_by_id: dict[int, Lot],
        serials_by_no: dict[str, Serial],
        genealogy_links: list[GenealogyLink],
    ) -> None:
        """Verify serial exists, is not held/scrapped/shipped, and links to PO + lots."""
        super().validate_dispatch(lots_by_id, serials_by_no, genealogy_links)

        if self.serial_no not in serials_by_no:
            raise ValueError(f"Unknown serial number: {self.serial_no}")

        serial = serials_by_no[self.serial_no]
        if serial.status.lower() == "shipped":
            raise ValueError(f"Serial {self.serial_no} has already been shipped")
        if serial.status.lower() == "scrapped":
            raise ValueError(f"Serial {self.serial_no} is scrapped and cannot be shipped")

        # F-05: Each shipped serial must be linked to its production order and lots
        consumed_links = [
            link
            for link in genealogy_links
            if link.po_id == serial.po_id
            and link.link_type.upper() in {"CONSUMPTION", "CONSUME"}
        ]
        if not consumed_links:
            raise ValueError(
                f"Serial {self.serial_no} (PO {serial.po_id}) is not linked to any consumed component lots"
            )

        # R-02: Block shipment if any upstream component lot is currently on hold
        for link in consumed_links:
            if link.parent_lot_id in lots_by_id:
                parent_lot = lots_by_id[link.parent_lot_id]
                if parent_lot.status.lower() == "hold":
                    raise ValueError(
                        f"Cannot ship serial {self.serial_no}: component lot {parent_lot.lot_id} is on hold"
                    )

    def to_genealogy_link(self, link_id: int, created_at: datetime) -> GenealogyLink:
        """Create a SHIP genealogy link tied to the finished serial number."""
        link = super().to_genealogy_link(link_id, created_at)
        link.serial_no = self.serial_no
        return link


@dataclass
class LotShipmentLine(ShipmentLine):
    """Specialized shipment line for bulk/lot-tracked shipments by quantity (F-05)."""

    def __init__(self, ship_id: int, lot_id: int, qty: float):
        super().__init__(ship_id=ship_id, serial_no=None, lot_id=lot_id, qty=qty)
        if self.lot_id is None or self.lot_id <= 0:
            raise ValueError("Lot ID must be positive")