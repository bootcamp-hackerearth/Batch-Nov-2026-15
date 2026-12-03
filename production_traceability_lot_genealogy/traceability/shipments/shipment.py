from sqlalchemy import Column, String, Date, ForeignKey

from traceability.database import Base


class Shipment(Base):

    __tablename__ = "shipment"

    ship_id = Column(String, primary_key=True)

    customer_id = Column(
        String,
        ForeignKey("customer.customer_id"),
        nullable=False
    )

    ship_date = Column(Date, nullable=False)