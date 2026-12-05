
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    event,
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
        nullable=True,
        index = True
    )

    child_lot_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("lot.lot_id"),
        nullable=True,
        index = True
    )

    po_id: Mapped[int | None] = mapped_column(
        ForeignKey("production_order.po_id"),
        nullable=True,
        index = True
    )

    operation_seq: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    serial_no: Mapped[str | None] = mapped_column(
        ForeignKey("serial.serial_no"),
        nullable=True,
        index = True
    )

    qty: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 3),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    # R-04: A correction must be a new row.
    corrects_link_id: Mapped[int | None] = mapped_column(
        ForeignKey("genealogy_link.link_id"),
        nullable=True
    )

    correction_reason: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )


# Reject changes to existing genealogy records.
@event.listens_for(GenealogyLink, "before_update")
def prevent_genealogy_update(mapper, connection, target):
    raise ValueError(
        "Genealogy records are append-only. "
        "Create a correction row instead of updating an existing row."
    )


# Reject deletion of genealogy records.
@event.listens_for(GenealogyLink, "before_delete")
def prevent_genealogy_delete(mapper, connection, target):
    raise ValueError(
        "Genealogy records cannot be deleted."
    )


# A correction row must identify the original row and explain the reason.
@event.listens_for(GenealogyLink, "before_insert")
def validate_genealogy_correction(mapper, connection, target):
    has_original = target.corrects_link_id is not None
    has_reason = (
        target.correction_reason is not None
        and bool(target.correction_reason.strip())
    )

    if has_original and not has_reason:
        raise ValueError(
            "A genealogy correction requires a reason."
        )

    if has_reason and not has_original:
        raise ValueError(
            "A correction reason requires corrects_link_id."
        )
