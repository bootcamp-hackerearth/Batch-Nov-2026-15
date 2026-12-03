
from datetime import datetime

from sqlalchemy import Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Shipment(Base):

    __tablename__ = "shipment"

    ship_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    ship_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )
