import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    String, Numeric, DateTime,
    CheckConstraint, ForeignKey, Index
)
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db


class GenealogyLink(db.Model):

    __tablename__ = "genealogy_link"

    link_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    link_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    parent_lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    child_lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    po_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=True
    )

    operation_seq: Mapped[Optional[int]] = mapped_column(
        db.Integer,
        nullable=True
    )

    serial_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    qty: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 3),
        nullable=True
    )

    reason: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    __table_args__ = (
    CheckConstraint(
        "link_type IN ('consume', 'split', 'merge', 'pack', 'ship')",
        name="check_genealogy_link_type"
    ),
    CheckConstraint(
        "qty IS NULL OR qty >= 0",
        name="check_genealogy_quantity"
    ),
    Index("ix_genealogy_parent_lot_id", "parent_lot_id"),
    Index("ix_genealogy_child_lot_id", "child_lot_id"),
)