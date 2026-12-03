
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class SerialNumber:
    serial_number: str
    product_id: str
    lot_id: UUID
    production_order: str

    serial_id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        if not self.serial_number:
            raise ValueError("Serial number cannot be empty")

        if not self.product_id:
            raise ValueError("Product ID cannot be empty")

        if not self.production_order:
            raise ValueError("Production order cannot be empty")
