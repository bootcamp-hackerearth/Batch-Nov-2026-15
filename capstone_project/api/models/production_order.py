
from sqlalchemy import DateTime, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api import db


class ProductionOrder(db.Model):
    __tablename__ = "production_order"

    po_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(100), nullable=False)
    qty_planned: Mapped[float] = mapped_column(Numeric(12, 3), nullable=False)
    qty_good: Mapped[float] = mapped_column(Numeric(12, 3), nullable=False)
    started_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    finished_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
