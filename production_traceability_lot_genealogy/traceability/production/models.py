
import uuid

from sqlalchemy import Column, String, Numeric, DateTime
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class ProductionOrder(Base):

    __tablename__ = "production_order"

    po_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    item_id = Column(String, nullable=False)
    qty_planned = Column(Numeric(12, 3), nullable=False)
    qty_good = Column(Numeric(12, 3), nullable=False, default=0)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
