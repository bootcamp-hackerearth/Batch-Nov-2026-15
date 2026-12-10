
from sqlalchemy import DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class ProductionOrder(Base):
    __tablename__ = "production_order"

    po_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(Text, nullable=False)

    qty_planned: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    qty_good: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    started_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    finished_at: Mapped[object | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
