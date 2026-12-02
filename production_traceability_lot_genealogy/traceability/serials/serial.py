import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class Serial(Base):

    __tablename__ = "serial"

    serial_no = Column(String, primary_key=True)
    item_id = Column(String, nullable=False)

    po_id = Column(
        UUID(as_uuid=True),
        ForeignKey("production_order.po_id"),
        nullable=False
    )

    produced_at = Column(DateTime(timezone=True), nullable=False)

    status = Column(String, nullable=False, default="produced")