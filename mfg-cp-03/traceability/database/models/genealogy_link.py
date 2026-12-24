
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class GenealogyLink(Base):
    __tablename__ = "genealogy_link"

    __table_args__ = (
        CheckConstraint(
            "link_type IN ('consume', 'split', 'merge', 'pack', 'ship')",
            name="ck_genealogy_link_type"
        ),
    )

    link_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    link_type: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    parent_lot_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    child_lot_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    po_id: Mapped[str | None] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=True
    )

    operation_seq: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    serial_no: Mapped[str | None] = mapped_column(
        String(255),
        ForeignKey("serial.serial_no"),
        nullable=True
    )


    qty: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )
    
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    corrects_link_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("genealogy_link.link_id"),
        nullable=True
    )
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
