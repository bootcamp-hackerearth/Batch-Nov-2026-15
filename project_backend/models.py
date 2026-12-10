import uuid
from datetime import datetime, timezone
from typing import Optional

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    String,
    Numeric,
    DateTime,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

db = SQLAlchemy()


# LOT TABLE
class Lot(db.Model):

    __tablename__ = "lot"

    lot_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    lot_number: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="available"
    )

    supplier_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    supplier_lot_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (

        CheckConstraint(
            "quantity >= 0",
            name="check_lot_quantity"
        ),

        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="check_lot_status"
        ),

        UniqueConstraint(
            "item_id",
            "supplier_id",
            "lot_number",
            name="uq_lot_item_supplier_number"
        )
    )


# PRODUCTION ORDER TABLE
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

    qty_planned: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    qty_good: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        default=0
    )

    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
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
        )
    )
