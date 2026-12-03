import uuid

from sqlalchemy import Column, String, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class Lot(Base):

    __tablename__ = "lot"

    lot_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    item_id = Column(String, nullable=False)

    lot_number = Column(String, nullable=False, unique=True)

    quantity = Column(Float, nullable=False)

    unit = Column(String, nullable=False)

    received_at = Column(DateTime(timezone=True), nullable=False)

    supplier_id = Column(String, nullable=False)

    supplier_lot_no = Column(String, nullable=True)

    status = Column(
        String,
        nullable=False,
        default="available"
    )