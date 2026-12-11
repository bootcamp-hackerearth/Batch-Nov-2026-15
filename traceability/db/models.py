from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, Numeric, String, UniqueConstraint, inspect
from sqlalchemy.orm import Mapped, mapped_column
from traceability.db.database import Base, engine


class Lot(Base):
    __tablename__ = "lot"
    __table_args__ = (
        UniqueConstraint("item_id", "supplier_id", "lot_number", name="uq_lot_item_supplier_number"),
        CheckConstraint("quantity >= 0", name="chk_lot_quantity_non_negative"),
        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed', 'depleted')",
            name="chk_lot_status",
        ),
    )

    lot_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(50), nullable=False)
    lot_number: Mapped[str] = mapped_column(String(80), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="KG")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="available")
    supplier_id: Mapped[str] = mapped_column(String(50), nullable=False)
    supplier_lot_no: Mapped[str] = mapped_column(String(80), nullable=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    def to_dict(self) -> dict:
        return {
            "lot_id": self.lot_id,
            "item_id": self.item_id,
            "lot_number": self.lot_number,
            "quantity": float(self.quantity),
            "unit": self.unit,
            "status": self.status,
            "supplier_id": self.supplier_id,
            "supplier_lot_no": self.supplier_lot_no,
            "received_at": self.received_at.isoformat() if self.received_at else None,
        }


class ProductionOrder(Base):
    __tablename__ = "production_order"
    __table_args__ = (
        CheckConstraint("qty_planned > 0", name="chk_po_qty_planned"),
        CheckConstraint("qty_good >= 0", name="chk_po_qty_good"),
        CheckConstraint("status IN ('planned', 'in_progress', 'completed')", name="chk_po_status"),
    )

    po_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(50), nullable=False)
    qty_planned: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    qty_good: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False, default=Decimal("0.000"))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="planned")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    def to_dict(self) -> dict:
        return {
            "po_id": self.po_id,
            "item_id": self.item_id,
            "qty_planned": float(self.qty_planned),
            "qty_good": float(self.qty_good),
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
        }


if __name__ == "__main__":
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("Connected to mfg_cp03_db. Tables found:", tables)
    for tbl in ("lot", "production_order"):
        cols = [c["name"] for c in inspector.get_columns(tbl)]
        print(f"  {tbl} columns ({len(cols)}): {cols}")
