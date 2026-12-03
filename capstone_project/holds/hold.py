
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Integer, String, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Lot(Base):

    __tablename__ = "lot"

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
