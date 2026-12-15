
from sqlalchemy import CheckConstraint, DateTime, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class Lot(Base):
    __tablename__ = "lot"

    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="ck_lot_status"
        ),
        CheckConstraint("quantity >= 0", name="ck_lot_qty_non_negative"),
        UniqueConstraint(
            "item_id", "lot_number", "supplier_id",
            name="uq_lot_item_number_supplier"
        ),
    )

    lot_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(String(100), nullable=False)

    lot_number: Mapped[str] = mapped_column(String(100), nullable=False)

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[str] = mapped_column(Text, nullable=False)

    supplier_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    supplier_lot_no: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    received_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
