import uuid

from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class GenealogyLink(Base):

    __tablename__ = "genealogy_link"

    link_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    link_type = Column(String, nullable=False)

    parent_lot_id = Column(UUID(as_uuid=True), nullable=True)

    child_lot_id = Column(UUID(as_uuid=True), nullable=True)

    po_id = Column(
        UUID(as_uuid=True),
        ForeignKey("production_order.po_id"),
        nullable=True
    )

    operation_seq = Column(Integer, nullable=True)

    serial_no = Column(
        String,
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    qty = Column(Numeric(12, 3), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False
    )