import uuid
from decimal import Decimal

from sqlalchemy import Integer, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from database import Base


class ShipmentLine(Base):
    __tablename__ = "shipment_line"

    ship_id: Mapped[int] = mapped_column(
        ForeignKey("shipment.ship_id"),
        primary_key=True
    )

    serial_no: Mapped[str | None] = mapped_column(
        ForeignKey("serial.serial_no"),
        primary_key=True,
        nullable=True
    )

    lot_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("lot.lot_id"),
        primary_key=True,
        nullable=True
    )

    qty: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )