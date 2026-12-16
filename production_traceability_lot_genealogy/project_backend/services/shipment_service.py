
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from extensions import db
from models.shipment import Shipment
from models.shipment_line import ShipmentLine
from models.serial import Serial
from models.lot import Lot
from models.genealogy_link import GenealogyLink


def parse_ship_date(value):
    if isinstance(value, date):
        return value

    if not isinstance(value, str) or not value.strip():
        raise ValueError("Shipment date is required")

    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("Shipment date must use YYYY-MM-DD format")


def create_shipment(customer_id, serial_numbers, ship_date):
    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("Customer ID is required")

    if not isinstance(serial_numbers, list) or not serial_numbers:
        raise ValueError("At least one serial number is required")

    if len(serial_numbers) != len(set(serial_numbers)):
        raise ValueError("Duplicate serial numbers are not allowed")

    shipment = Shipment(
        ship_id="SHIP-" + str(uuid.uuid4()),
        customer_id=customer_id.strip(),
        ship_date=parse_ship_date(ship_date)
    )

    try:
        db.session.add(shipment)
        db.session.flush()

        for serial_no in serial_numbers:
            serial = Serial.query.filter_by(
                serial_no=serial_no
            ).with_for_update().first()

            if serial is None:
                raise ValueError("Serial not found: " + serial_no)

            if serial.status != "produced" or serial.shipped:
                raise ValueError(
                    "Serial is not available for shipment: " + serial_no
                )

            db.session.add(
                ShipmentLine(
                    ship_id=shipment.ship_id,
                    serial_no=serial.serial_no,
                    lot_id=None,
                    qty=Decimal("1")
                )
            )

            serial.status = "shipped"
            serial.shipped = True

            db.session.add(
                GenealogyLink(
                    link_type="ship",
                    serial_no=serial.serial_no,
                    qty=Decimal("1")
                )
            )

        db.session.commit()
        return shipment

    except Exception:
        db.session.rollback()
        raise


def create_bulk_lot_shipment(customer_id, lot_id, quantity, ship_date):
    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("Customer ID is required")

    try:
        qty = Decimal(str(quantity))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Quantity must be a valid number")

    if not qty.is_finite() or qty <= 0:
        raise ValueError("Quantity must be greater than zero")

    try:
        lot = Lot.query.filter_by(
            lot_id=lot_id
        ).with_for_update().first()

        if lot is None:
            raise ValueError("Lot not found")

        if lot.status in ("hold", "consumed"):
            raise ValueError("Held or consumed lots cannot be shipped")

        if qty > Decimal(str(lot.quantity)):
            raise ValueError("Shipment quantity exceeds available lot quantity")

        shipment = Shipment(
            ship_id="SHIP-" + str(uuid.uuid4()),
            customer_id=customer_id.strip(),
            ship_date=parse_ship_date(ship_date)
        )

        db.session.add(shipment)
        db.session.flush()

        db.session.add(
            ShipmentLine(
                ship_id=shipment.ship_id,
                serial_no=None,
                lot_id=lot.lot_id,
                qty=qty
            )
        )

        lot.quantity = Decimal(str(lot.quantity)) - qty

        if lot.quantity == 0:
            lot.status = "consumed"

        db.session.add(
            GenealogyLink(
                link_type="ship",
                parent_lot_id=lot.lot_id,
                qty=qty
            )
        )

        db.session.commit()
        return shipment

    except Exception:
        db.session.rollback()
        raise


def get_all_shipments():
    return Shipment.query.order_by(
        Shipment.ship_date.desc()
    ).all()


def get_shipment_by_id(ship_id):
    shipment = Shipment.query.filter_by(ship_id=ship_id).first()

    if shipment is None:
        raise ValueError("Shipment not found")

    return shipment


def get_shipment_lines(ship_id):
    get_shipment_by_id(ship_id)

    return ShipmentLine.query.filter_by(
        ship_id=ship_id
    ).all()
