from sqlalchemy import Column, String, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class ShipmentLine(Base):

    __tablename__ = "shipment_line"
    
    ship_id = Column(
        String,
        ForeignKey("shipment.ship_id"),
        nullable=False
    )

    serial_no = Column(
        String,
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    lot_id = Column(UUID(as_uuid=True), nullable=True)

    qty = Column(Numeric(12, 3), nullable=False)