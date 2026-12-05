from decimal import Decimal
import uuid

from sqlalchemy import DateTime, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from database import Base

HOLD_STATUSES = {"on_hold", "hold", "held"}


class LotError(Exception):
    """Base exception for lot validation and rule violations."""


class DuplicateLotError(LotError):
    """Raised when a lot number already exists for the same item and supplier."""


class InvalidQuantityError(LotError):
    """Raised when a quantity is negative or invalid."""


class LotOnHoldError(LotError):
    """Raised when an operation is attempted on a lot currently on hold."""


class Lot(Base):
    __tablename__ = "lot"
    __table_args__ = (
        UniqueConstraint(
            "item_id",
            "supplier_id",
            "lot_number",
            name="uq_lot_item_supplier_lot_number",
        ),
    )

    lot_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    item_id: Mapped[str] = mapped_column(String, nullable=False)
    lot_number: Mapped[str] = mapped_column(String, nullable=False)

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(String, nullable=False)

    received_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    supplier_id: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    supplier_lot_no: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="available"
    )

    @property
    def is_on_hold(self) -> bool:
        return self.status.strip().lower() in HOLD_STATUSES

    def assert_not_on_hold(self, action: str = "processed") -> None:
        if self.is_on_hold:
            raise LotOnHoldError(
                f"Lot {self.lot_number} (lot_id={self.lot_id}) is on hold and cannot be {action}."
            )


def validate_non_negative_quantity(value: Decimal | float | int, field_name: str = "quantity") -> Decimal:
    qty = Decimal(str(value))
    if qty < Decimal("0.000"):
        raise InvalidQuantityError(f"{field_name} cannot be negative: {qty}")
    return qty