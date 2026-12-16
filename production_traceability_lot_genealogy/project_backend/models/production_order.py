from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlalchemy import String, Numeric, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db


class ProductionOrder(db.Model):

    __tablename__ = "production_order"

    po_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    qty_planned: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    qty_good: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        default=Decimal("0")
    )

    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True
    )

    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "qty_planned >= 0",
            name="check_planned_quantity"
        ),
        CheckConstraint(
            "qty_good >= 0",
            name="check_good_quantity"
        ),
        CheckConstraint(
            "qty_good <= qty_planned",
            name="check_good_not_more_than_planned"
        ),
    )
