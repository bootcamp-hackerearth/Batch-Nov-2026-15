from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    inspect,
)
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


class Serial(Base):
    __tablename__ = "serial"
    __table_args__ = (
        CheckConstraint(
            "status IN ('produced', 'in_stock', 'shipped', 'recalled', 'scrapped')",
            name="chk_serial_status",
        ),
    )

    serial_no: Mapped[str] = mapped_column(String(60), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(50), nullable=False)
    po_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("production_order.po_id", ondelete="RESTRICT"), nullable=False
    )
    lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id", ondelete="RESTRICT"), nullable=True
    )
    produced_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="produced")

    def to_dict(self) -> dict:
        return {
            "serial_no": self.serial_no,
            "item_id": self.item_id,
            "po_id": self.po_id,
            "lot_id": self.lot_id,
            "produced_at": self.produced_at.isoformat() if self.produced_at else None,
            "status": self.status,
        }


class GenealogyLink(Base):
    __tablename__ = "genealogy_link"
    __table_args__ = (
        CheckConstraint(
            "link_type IN ('consume', 'split', 'merge', 'pack', 'ship', 'correction')",
            name="chk_link_type",
        ),
        CheckConstraint("qty > 0", name="chk_link_qty_positive"),
    )

    link_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    link_type: Mapped[str] = mapped_column(String(20), nullable=False)
    parent_lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id", ondelete="RESTRICT"), nullable=True
    )
    child_lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id", ondelete="RESTRICT"), nullable=True
    )
    po_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("production_order.po_id", ondelete="RESTRICT"), nullable=True
    )
    operation_seq: Mapped[int | None] = mapped_column(Integer, nullable=True)
    serial_no: Mapped[str | None] = mapped_column(
        String(60), ForeignKey("serial.serial_no", ondelete="RESTRICT"), nullable=True
    )
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    def to_dict(self) -> dict:
        return {
            "link_id": self.link_id,
            "link_type": self.link_type,
            "parent_lot_id": self.parent_lot_id,
            "child_lot_id": self.child_lot_id,
            "po_id": self.po_id,
            "operation_seq": self.operation_seq,
            "serial_no": self.serial_no,
            "qty": float(self.qty),
            "reason": self.reason,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Shipment(Base):
    __tablename__ = "shipment"

    ship_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str] = mapped_column(String(50), nullable=False)
    ship_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    def to_dict(self) -> dict:
        return {
            "ship_id": self.ship_id,
            "customer_id": self.customer_id,
            "ship_date": self.ship_date.isoformat() if self.ship_date else None,
        }


class ShipmentLine(Base):
    __tablename__ = "shipment_line"
    __table_args__ = (
        CheckConstraint("qty > 0", name="chk_shipline_qty_positive"),
        CheckConstraint("serial_no IS NOT NULL OR lot_id IS NOT NULL", name="chk_shipline_target_present"),
    )

    line_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ship_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("shipment.ship_id", ondelete="RESTRICT"), nullable=False
    )
    serial_no: Mapped[str | None] = mapped_column(
        String(60), ForeignKey("serial.serial_no", ondelete="RESTRICT"), nullable=True
    )
    lot_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("lot.lot_id", ondelete="RESTRICT"), nullable=True
    )
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)

    def to_dict(self) -> dict:
        return {
            "line_id": self.line_id,
            "ship_id": self.ship_id,
            "serial_no": self.serial_no,
            "lot_id": self.lot_id,
            "qty": float(self.qty),
        }


if __name__ == "__main__":
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("Connected to mfg_cp03_db. Tables found:", tables)
    for tbl in ("lot", "production_order", "serial", "genealogy_link", "shipment", "shipment_line"):
        cols = [c["name"] for c in inspector.get_columns(tbl)]
        print(f"  {tbl} columns ({len(cols)}): {cols}")
