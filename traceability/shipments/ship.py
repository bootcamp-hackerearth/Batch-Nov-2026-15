
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4


@dataclass
class Shipment:
    customer_id: str
    ship_date: datetime

    shipment_id: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        if not self.customer_id:
            raise ValueError("Customer ID cannot be empty")

        if not isinstance(self.ship_date, datetime):
            raise ValueError("Invalid shipment date")


@dataclass
class ShipmentItem:
    shipment_id: UUID

    serial_number: str | None = None
    lot_id: UUID | None = None
    quantity: Decimal | None = None

    item_id: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        # A shipment item must reference either a serial or a lot
        if (self.serial_number is None) == (self.lot_id is None):
            raise ValueError(
                "Provide either a serial number or a lot ID"
            )

        # Serial shipment represents one finished product
        if self.serial_number is not None:
            if not self.serial_number.strip():
                raise ValueError("Serial number cannot be empty")

            if self.quantity is not None:
                raise ValueError(
                    "Quantity must not be specified for a serial"
                )

        # Bulk lot shipment requires a positive quantity
        if self.lot_id is not None:
            if self.quantity is None:
                raise ValueError(
                    "Quantity is required for a lot shipment"
                )

            self.quantity = Decimal(str(self.quantity))

            if self.quantity <= 0:
                raise ValueError(
                    "Shipment quantity must be positive"
                )
