
from sqlalchemy import CheckConstraint, DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class Lot(Base):
    __tablename__ = "lot"

    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="ck_lot_status"
        ),
    )

    lot_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(Text, nullable=False)

    lot_number: Mapped[str] = mapped_column(Text, nullable=False)

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[str] = mapped_column(Text, nullable=False)

    supplier_id: Mapped[str | None] = mapped_column(
        Text,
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
