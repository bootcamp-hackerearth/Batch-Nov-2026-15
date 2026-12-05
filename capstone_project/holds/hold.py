from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

HOLD_STATUS = "ON_HOLD"


class LotError(Exception):
    """Base exception for lot validation and rule violations."""


class DuplicateLotError(LotError):
    """Raised when a lot number already exists for the same item and supplier."""


class InvalidQuantityError(LotError):
    """Raised when a quantity is invalid or negative."""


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

    lot_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    item_id: Mapped[int] = mapped_column(Integer, nullable=False)

    lot_number: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    supplier_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    supplier_lot_no: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    @property
    def is_on_hold(self) -> bool:
        return self.status.strip().upper() in {"ON_HOLD", "HOLD", "HELD"}

    def assert_not_on_hold(self, action: str = "processed") -> None:
        if self.is_on_hold:
            raise LotOnHoldError(
                f"Lot {self.lot_number} (lot_id={self.lot_id}) is on hold and cannot be {action}."
            )


def validate_non_negative_quantity(value: Decimal, field_name: str = "quantity") -> Decimal:
    qty = Decimal(str(value))
    if qty < Decimal("0.00"):
        raise InvalidQuantityError(f"{field_name} cannot be negative: {qty}")
    return qty