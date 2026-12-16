import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    String,
    Numeric,
    DateTime,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db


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

    quantity: Mapped[Decimal] = mapped_column(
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

    supplier_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    supplier_lot_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )
    
    notes: Mapped[Optional[str]] = mapped_column(
    String(255),
    nullable=True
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
