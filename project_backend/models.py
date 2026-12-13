import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import ForeignKey
from sqlalchemy import Date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    String,
    Numeric,
    DateTime,
    CheckConstraint,
    UniqueConstraint,
    ForeignKey,
    Integer
)
from sqlalchemy.orm import Mapped, mapped_column

db = SQLAlchemy()


# LOT TABLE
class Lot(db.Model):

    __tablename__ = "lot"

    lot_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    lot_number: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    quantity: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="available"
    )

    supplier_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    supplier_lot_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (

        CheckConstraint(
            "quantity >= 0",
            name="check_lot_quantity"
        ),

        CheckConstraint(
            "status IN ('available', 'hold', 'released', 'consumed')",
            name="check_lot_status"
        ),

        UniqueConstraint(
            "item_id",
            "supplier_id",
            "lot_number",
            name="uq_lot_item_supplier_number"
        )
    )


# PRODUCTION ORDER TABLE
class ProductionOrder(db.Model):

    __tablename__ = "production_order"

    po_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    qty_planned: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    qty_good: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        default=0
    )

    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (

        CheckConstraint(
            "qty_planned >= 0",
            name="check_planned_quantity"
        ),

        CheckConstraint(
            "qty_good >= 0",
            name="check_good_quantity"
        ),

        CheckConstraint(
            "qty_good <= qty_planned",
            name="check_good_not_more_than_planned"
        )
    )

# SERIAL TABLE
class Serial(db.Model):

    __tablename__ = "serial"

    serial_no: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    po_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=False
    )

    produced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="produced"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('produced', 'shipped', 'scrapped')",
            name="check_serial_status"
        ),
    )
    
# GENEALOGY LINK TABLE
class GenealogyLink(db.Model):

    __tablename__ = "genealogy_link"

    link_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    link_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    parent_lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    child_lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    po_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("production_order.po_id"),
        nullable=True
    )

    operation_seq: Mapped[Optional[int]] = mapped_column(
        db.Integer,
        nullable=True
    )

    serial_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    qty: Mapped[Optional[float]] = mapped_column(
        Numeric(12, 3),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint(
            "link_type IN ('consume', 'split', 'merge', 'pack', 'ship')",
            name="check_genealogy_link_type"
        ),
        CheckConstraint(
            "qty IS NULL OR qty >= 0",
            name="check_genealogy_quantity"
        ),
    )
    

# SHIPMENT TABLE
class Shipment(db.Model):

    __tablename__ = "shipment"

    ship_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    customer_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    ship_date: Mapped[datetime] = mapped_column(
        Date,
        nullable=False
    )


# SHIPMENT LINE TABLE
class ShipmentLine(db.Model):

    __tablename__ = "shipment_line"

    line_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    ship_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("shipment.ship_id"),
        nullable=False
    )

    serial_no: Mapped[Optional[str]] = mapped_column(
        String(100),
        ForeignKey("serial.serial_no"),
        nullable=True
    )

    lot_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=True
    )

    qty: Mapped[float] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "qty > 0",
            name="check_shipment_quantity"
        ),
        CheckConstraint(
            "(serial_no IS NOT NULL AND lot_id IS NULL) OR "
            "(serial_no IS NULL AND lot_id IS NOT NULL)",
            name="check_shipment_line_reference"
        ),
    )
