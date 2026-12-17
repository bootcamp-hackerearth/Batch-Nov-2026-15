
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api import db


class GenealogyLink(db.Model):
    __tablename__ = "genealogy_link"

    link_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    link_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )
    parent_lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id"), nullable=True , index = True
    )
    child_lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id"), nullable=True , index = True
    )
    po_id: Mapped[str | None] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=True , index = True
    )
    operation_seq: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    serial_no: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("serial.serial_no"), nullable=True
    )
    qty: Mapped[float] = mapped_column(
        Numeric(12, 3), nullable=False
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )
