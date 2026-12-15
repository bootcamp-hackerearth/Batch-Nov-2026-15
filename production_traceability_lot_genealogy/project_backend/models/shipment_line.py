import uuid
from datetime import datetime, timezone

from typing import Optional
from sqlalchemy import (
    String, Numeric, DateTime,
    CheckConstraint, UniqueConstraint, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column

from . import db

class ShipmentLine(db.Model):

    __tablename__ = "shipment_line"

    line_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    ship_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("shipment.ship_id"),
        nullable=False
    )

    serial_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    qty: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "qty > 0",
            name="check_shipment_quantity"
        ),
        CheckConstraint(
            "(serial_no IS NOT NULL AND lot_id IS NULL) OR "
            "(serial_no IS NULL AND lot_id IS NOT NULL)",
            name="check_shipment_line_reference"
        ),
    )
