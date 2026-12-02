
import uuid

from sqlalchemy import (
    Column,
    String,
    Numeric,
    DateTime,
    CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class Lot(Base):

    __tablename__ = "lot"

    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="check_lot_status"
        ),
    )

    lot_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    item_id = Column(String, nullable=False)
    lot_number = Column(String, nullable=False)
    quantity = Column(Numeric(12, 3), nullable=False)
    unit = Column(String, nullable=False)
    status = Column(String, nullable=False, default="available")
    supplier_id = Column(String, nullable=True)
    supplier_lot_no = Column(String, nullable=True)
    received_at = Column(DateTime(timezone=True), nullable=False)
