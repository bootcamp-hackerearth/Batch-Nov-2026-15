
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db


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
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    status: Mapped[str] = mapped_column(
    String(20),
    nullable=False,
    default="produced"
)

    shipped: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )
