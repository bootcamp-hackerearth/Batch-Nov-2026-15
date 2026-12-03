
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4


@dataclass
class Consumption:
    production_order: str
    operation_seq: int
    lot_id: UUID
    qty_used: Decimal
    consumed_at: datetime

    consumption_id: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        # Convert quantity to Decimal
        self.qty_used = Decimal(str(self.qty_used))

        # Validate production order
        if not self.production_order:
            raise ValueError("Production order cannot be empty")

        # Validate operation sequence
        if self.operation_seq <= 0:
            raise ValueError("Operation sequence must be positive")

        # Validate consumed quantity
        if self.qty_used <= 0:
            raise ValueError("Consumed quantity must be positive")

        # Validate timestamp
        if not isinstance(self.consumed_at, datetime):
            raise ValueError("Invalid consumption timestamp")
