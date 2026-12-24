
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class Serial(Base):
    __tablename__ = "serial"

    __table_args__ = (
        CheckConstraint(
            "status IN ('produced', 'shipped', 'scrapped')",
            name="ck_serial_status"
        ),
    )

    serial_no: Mapped[str] = mapped_column(
        String(255),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    po_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=False
    )

    produced_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
