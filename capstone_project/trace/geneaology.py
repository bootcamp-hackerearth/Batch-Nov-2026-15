
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from database import Base


class GenealogyLink(Base):
    __tablename__ = "genealogy_link"

    link_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    link_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    parent_lot_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    child_lot_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    po_id: Mapped[int | None] = mapped_column(
        ForeignKey("production_order.po_id"),
        nullable=True
    )

    operation_seq: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    serial_no: Mapped[str | None] = mapped_column(
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    qty: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 3),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
