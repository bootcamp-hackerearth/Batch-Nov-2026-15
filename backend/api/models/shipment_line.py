
import uuid

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api import db


class ShipmentLine(db.Model):
    __tablename__ = "shipment_line"

    shipment_line_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    ship_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("shipment.ship_id"),
        nullable=False
    )
    serial_no: Mapped[str | None] = mapped_column(
        String(100),
        ForeignKey("serial.serial_no"),
        nullable=True
    )
    lot_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )
    qty: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )
