
from datetime import datetime

from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Serial(Base):
    __tablename__ = "serial"

    serial_no: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    po_id: Mapped[int] = mapped_column(
        ForeignKey("production_order.po_id"),
        nullable=False,
        index = True
    )

    produced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="produced"
    )
