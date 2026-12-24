"""Domain classes mirroring the TDD section 13 tables (S1-T12, T15, T18)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any, Optional


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LotStatus(str, Enum):
    AVAILABLE = "available"
    HOLD = "hold"
    RELEASED = "released"
    CONSUMED = "consumed"


class LinkType(str, Enum):
    CONSUME = "consume"
    SPLIT = "split"
    MERGE = "merge"
    PACK = "pack"
    SHIP = "ship"


class SerialStatus(str, Enum):
    PRODUCED = "produced"
    SHIPPED = "shipped"
    SCRAPPED = "scrapped"


@dataclass(slots=True)
class Lot:
    lot_id: str
    item_id: str
    lot_number: str
    quantity: Decimal
    unit: str
    status: LotStatus = LotStatus.AVAILABLE
    supplier_id: Optional[str] = None
    supplier_lot_no: Optional[str] = None
    received_at: datetime = field(default_factory=utcnow)

    def to_dict(self) -> dict[str, Any]:
        return {"lot_id": self.lot_id, "item_id": self.item_id, "lot_number": self.lot_number,
                "quantity": self.quantity, "unit": self.unit, "status": self.status.value,
                "supplier_id": self.supplier_id, "supplier_lot_no": self.supplier_lot_no,
                "received_at": self.received_at}


@dataclass(slots=True)
class ProductionOrder:
    po_id: str
    item_id: str
    qty_planned: Decimal
    qty_good: Decimal = Decimal("0.000")
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None


@dataclass(slots=True)
class Serial:
    serial_no: str
    item_id: str
    po_id: str
    produced_at: datetime = field(default_factory=utcnow)
    status: SerialStatus = SerialStatus.PRODUCED


@dataclass(frozen=True, slots=True)
class GenealogyLink:
    """Append-only (R-04). `reason`/`corrects_link_id` are only set on correction rows."""
    link_id: str
    link_type: LinkType
    qty: Decimal
    created_at: datetime
    parent_lot_id: Optional[str] = None
    child_lot_id: Optional[str] = None
    po_id: Optional[str] = None
    operation_seq: Optional[int] = None
    serial_no: Optional[str] = None
    reason: Optional[str] = None
    corrects_link_id: Optional[str] = None


@dataclass(frozen=True, slots=True)
class Shipment:
    ship_id: str
    customer_id: str
    ship_date: date


@dataclass(frozen=True, slots=True)
class ShipmentLine:
    ship_id: str
    qty: Decimal
    serial_no: Optional[str] = None
    lot_id: Optional[str] = None


@dataclass(frozen=True, slots=True)
class HoldEvent:
    lot_id: str
    action: str          # "hold" | "release"
    note: str            # reason, or quality approval reference
    at: datetime
