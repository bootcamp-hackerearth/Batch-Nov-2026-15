
from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from api import db


class Serial(db.Model):
    __tablename__ = "serial"

    serial_no: Mapped[str] = mapped_column(
        String(100), primary_key=True
    )
    item_id: Mapped[str] = mapped_column(String(100), nullable=False)
    item_name: Mapped[str | None] = mapped_column(
    String(150), nullable=True
   )
    po_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=False
    )
    produced_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="produced"
    )
