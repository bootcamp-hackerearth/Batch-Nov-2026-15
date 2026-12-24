
from sqlalchemy import Date, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from traceability.database.base import Base


class Shipment(Base):
    __tablename__ = "shipment"

    ship_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    customer_id: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    ship_date: Mapped[object] = mapped_column(
        Date,
        nullable=False
    )
