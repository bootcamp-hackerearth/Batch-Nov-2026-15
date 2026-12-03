
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


class LotStatus(Enum):
    AVAILABLE = "available"
    HOLD = "hold"
    RELEASED = "released"
    CONSUMED = "consumed"


@dataclass
class Lot:
    item_id: str
    lot_number: str
    quantity: Decimal
    unit: str
    received_at: datetime

    lot_id: UUID = field(default_factory=uuid4)
    status: LotStatus = LotStatus.AVAILABLE
    supplier_id: str | None = None
    supplier_lot_no: str | None = None

    def __post_init__(self):
        self.quantity = Decimal(str(self.quantity))

        if not self.item_id:
            raise ValueError("Item ID cannot be empty")

        if not self.lot_number:
            raise ValueError("Lot number cannot be empty")

        if self.quantity < 0:
            raise ValueError("Lot quantity cannot be negative")

        if not self.unit:
            raise ValueError("Unit cannot be empty")

        if isinstance(self.status, str):
            self.status = LotStatus(self.status)


@dataclass
class GenealogyLink:
    parent_lot_id: UUID
    child_lot_id: UUID
    operation: str
    quantity: Decimal

    link_id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    reason: str | None = None

    def __post_init__(self):
        self.quantity = Decimal(str(self.quantity))

        if self.quantity <= 0:
            raise ValueError("Link quantity must be positive")

        if self.parent_lot_id == self.child_lot_id:
            raise ValueError("Parent and child lots cannot be the same")

        if not self.operation:
            raise ValueError("Operation cannot be empty")
