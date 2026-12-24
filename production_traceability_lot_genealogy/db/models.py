from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

from traceability.ids import new_uuid

db = SQLAlchemy()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_today():
    return datetime.now(timezone.utc).date()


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

    lot_id = db.Column(db.CHAR(36), primary_key=True, default=new_uuid)
    item_id = db.Column(db.String(64), nullable=False)
    lot_number = db.Column(db.String(64), nullable=False)
    quantity = db.Column(db.Numeric(12, 3), nullable=False)
    unit = db.Column(db.String(16), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="available")
    supplier_id = db.Column(db.String(64), nullable=True)
    supplier_lot_no = db.Column(db.String(64), nullable=True)
    received_at = db.Column(db.DateTime, nullable=False, default=utc_now)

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

    po_id = db.Column(db.String(64), primary_key=True)
    item_id = db.Column(db.String(64), nullable=False)
    qty_planned = db.Column(db.Numeric(12, 3), nullable=False)
    qty_good = db.Column(db.Numeric(12, 3), nullable=False, default=0)
    started_at = db.Column(db.DateTime, nullable=False, default=utc_now)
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


class SerialModel(db.Model):
    __tablename__ = "serial"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('produced', 'shipped', 'recalled', 'scrapped')",
            name="ck_serial_status_valid",
        ),
    )

    serial_no = db.Column(db.String(64), primary_key=True)
    item_id = db.Column(db.String(64), nullable=False)
    po_id = db.Column(
        db.String(64),
        db.ForeignKey("production_order.po_id", ondelete="RESTRICT"),
        nullable=False,
    )
    produced_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    status = db.Column(db.String(20), nullable=False, default="produced")

    def to_dict(self) -> dict:
        return {
            "serial_no": self.serial_no,
            "item_id": self.item_id,
            "po_id": self.po_id,
            "produced_at": self.produced_at.isoformat() if self.produced_at else None,
            "status": self.status,
        }


class GenealogyLinkModel(db.Model):
    __tablename__ = "genealogy_link"
    __table_args__ = (
        db.CheckConstraint(
            "link_type IN ('CONSUMPTION', 'PRODUCE', 'SPLIT', 'MERGE', 'SHIP', 'CORRECTION')",
            name="ck_genealogy_link_type",
        ),
        db.Index("idx_genealogy_parent", "parent_lot_id"),
        db.Index("idx_genealogy_child", "child_lot_id"),
        db.Index("idx_genealogy_po", "po_id"),
        db.Index("idx_genealogy_serial", "serial_no"),
    )

    link_id = db.Column(db.CHAR(36), primary_key=True, default=new_uuid)
    link_type = db.Column(db.String(20), nullable=False)
    parent_lot_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("lot.lot_id", ondelete="RESTRICT"),
        nullable=True,
    )
    child_lot_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("lot.lot_id", ondelete="RESTRICT"),
        nullable=True,
    )
    po_id = db.Column(
        db.String(64),
        db.ForeignKey("production_order.po_id", ondelete="RESTRICT"),
        nullable=True,
    )
    operation_seq = db.Column(db.Integer, nullable=True)
    serial_no = db.Column(
        db.String(64),
        db.ForeignKey("serial.serial_no", ondelete="RESTRICT"),
        nullable=True,
    )
    qty = db.Column(db.Numeric(12, 3), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    reason = db.Column(db.String(255), nullable=True)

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
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "reason": self.reason,
        }


class ShipmentModel(db.Model):
    __tablename__ = "shipment"

    ship_id = db.Column(db.String(64), primary_key=True)
    customer_id = db.Column(db.String(64), nullable=False)
    ship_date = db.Column(db.Date, nullable=False, default=utc_today)

    lines = db.relationship("ShipmentLineModel", backref="shipment", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "ship_id": self.ship_id,
            "customer_id": self.customer_id,
            "ship_date": self.ship_date.isoformat() if self.ship_date else None,
            "lines": [line.to_dict() for line in self.lines],
        }


class ShipmentLineModel(db.Model):
    __tablename__ = "shipment_line"
    __table_args__ = (
        db.CheckConstraint("qty > 0", name="ck_shipline_qty_positive"),
        db.CheckConstraint("lot_id IS NOT NULL OR serial_no IS NOT NULL", name="ck_shipline_lot_or_serial"),
    )

    line_id = db.Column(db.CHAR(36), primary_key=True, default=new_uuid)
    ship_id = db.Column(
        db.String(64),
        db.ForeignKey("shipment.ship_id", ondelete="CASCADE"),
        nullable=False,
    )
    lot_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("lot.lot_id", ondelete="RESTRICT"),
        nullable=True,
    )
    serial_no = db.Column(
        db.String(64),
        db.ForeignKey("serial.serial_no", ondelete="RESTRICT"),
        nullable=True,
    )
    qty = db.Column(db.Numeric(12, 3), nullable=False)

    def to_dict(self) -> dict:
        return {
            "line_id": self.line_id,
            "ship_id": self.ship_id,
            "lot_id": self.lot_id,
            "serial_no": self.serial_no,
            "qty": float(self.qty),
        }


class HoldModel(db.Model):
    __tablename__ = "hold"
    __table_args__ = (
        db.Index("idx_hold_lot", "lot_id"),
    )

    hold_id = db.Column(db.CHAR(36), primary_key=True, default=new_uuid)
    lot_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("lot.lot_id", ondelete="RESTRICT"),
        nullable=False,
    )
    reason = db.Column(db.String(255), nullable=False)
    placed_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    released_at = db.Column(db.DateTime, nullable=True)
    released_by = db.Column(db.String(100), nullable=True)

    def to_dict(self) -> dict:
        return {
            "hold_id": self.hold_id,
            "lot_id": self.lot_id,
            "reason": self.reason,
            "placed_at": self.placed_at.isoformat() if self.placed_at else None,
            "released_at": self.released_at.isoformat() if self.released_at else None,
            "released_by": self.released_by,
        }