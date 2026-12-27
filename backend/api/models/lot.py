
import uuid

from sqlalchemy import DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api import db


class Lot(db.Model):
    __tablename__ = "lot"

    lot_id: Mapped[str] = mapped_column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    item_id: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    item_name: Mapped[str | None] = mapped_column(
    String(150), nullable=True
    )

    lot_number: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3), nullable=False
    )

    unit: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="available"
    )

    hold_reason: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    quality_approval_ref: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    supplier_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    supplier_lot_no: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    received_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
