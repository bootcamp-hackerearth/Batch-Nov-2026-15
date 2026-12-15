from sqlalchemy import String, Date
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date
from . import db

class Shipment(db.Model):
    __tablename__ = "shipment"

    ship_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    customer_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    ship_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )