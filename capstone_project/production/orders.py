from datetime import datetime
from decimal import Decimal

from sqlalchemy import Integer, Numeric, DateTime, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class ProductionOrder(Base):
    __tablename__ = "production_order"

    po_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    item_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("item.item_id"),
        nullable=False
    )

    qty_planned: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    qty_good: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )