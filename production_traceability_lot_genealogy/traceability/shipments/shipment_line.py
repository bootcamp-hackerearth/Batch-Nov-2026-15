from sqlalchemy import (
    Column,
    String,
    Integer,
    Numeric,
    ForeignKey,
    CheckConstraint
)

from traceability.database import Base


class ShipmentLine(Base):

    __tablename__ = "shipment_line"

    line_id = Column(Integer, primary_key=True, autoincrement=True)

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

    lot_id = Column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    qty = Column(Numeric(12, 3), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "qty > 0",
            name="check_shipment_qty"
        ),
        CheckConstraint(
            "(serial_no IS NOT NULL AND lot_id IS NULL) OR "
            "(serial_no IS NULL AND lot_id IS NOT NULL)",
            name="check_shipment_item"
        ),
    )