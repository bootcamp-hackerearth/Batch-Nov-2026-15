import uuid
from datetime import datetime, timezone

from typing import Optional
from sqlalchemy import (
    String, Numeric, DateTime,
    CheckConstraint, UniqueConstraint, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column

from . import db

class Serial(db.Model):

    __tablename__ = "serial"

    serial_no: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    po_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=False
    )

    produced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="produced"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('produced', 'shipped', 'scrapped')",
            name="check_serial_status"
        ),
    )