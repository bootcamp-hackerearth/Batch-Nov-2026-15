from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class LotModel(db.Model):
    __tablename__ = "lot"
    __table_args__ = (
        db.UniqueConstraint("item_id", "supplier_id", "lot_number", name="uq_lot_item_supplier"),
        db.CheckConstraint("quantity >= 0", name="ck_lot_quantity_non_negative"),
        db.CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="ck_lot_status_valid",
        ),
    )

    lot_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    item_id = db.Column(db.Integer, nullable=False)
    lot_number = db.Column(db.String(64), nullable=False)
    quantity = db.Column(db.Numeric(12, 3), nullable=False)
    unit = db.Column(db.String(16), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="available")
    supplier_id = db.Column(db.Integer, nullable=False)
    supplier_lot_no = db.Column(db.String(64), nullable=True)
    received_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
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


class ProductionOrderModel(db.Model):
    __tablename__ = "production_order"
    __table_args__ = (
        db.CheckConstraint("qty_planned > 0", name="ck_po_qty_planned_positive"),
        db.CheckConstraint("qty_good >= 0", name="ck_po_qty_good_non_negative"),
    )

    po_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    item_id = db.Column(db.Integer, nullable=False)
    qty_planned = db.Column(db.Numeric(12, 3), nullable=False)
    qty_good = db.Column(db.Numeric(12, 3), nullable=False, default=0)
    started_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    finished_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self) -> dict:
        return {
            "po_id": self.po_id,
            "item_id": self.item_id,
            "qty_planned": float(self.qty_planned),
            "qty_good": float(self.qty_good),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
        }