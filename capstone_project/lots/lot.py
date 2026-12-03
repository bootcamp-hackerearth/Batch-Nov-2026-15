
import uuid

from sqlalchemy import String, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid

from database import Base


class Lot(Base):
    __tablename__ = "lot"

    lot_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    item_id: Mapped[str] = mapped_column(String, nullable=False)
    lot_number: Mapped[str] = mapped_column(String, nullable=False)

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(String, nullable=False)

    received_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    supplier_id: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    supplier_lot_no: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="available"
    )
