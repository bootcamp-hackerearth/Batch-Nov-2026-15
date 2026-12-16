from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from extensions import db
from models.production_order import ProductionOrder
from models.lot import Lot
from models.genealogy_link import GenealogyLink


def parse_datetime(value):
    if not value:
        return None

    try:
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"

        parsed = datetime.fromisoformat(value)

       
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)

        return parsed

    except (ValueError, TypeError, AttributeError):
        raise ValueError("Date must be a valid ISO datetime")


def create_order(data):
    required_fields = ["po_id", "item_id", "qty_planned"]

    for field in required_fields:
        if not data.get(field):
            raise ValueError("{} is required".format(field))

    try:
        planned = Decimal(str(data["qty_planned"]))
        good = Decimal(str(data.get("qty_good", 0)))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Production quantities must be valid numbers")

    if not planned.is_finite() or planned <= 0:
        raise ValueError("Planned quantity must be greater than zero")

    if not good.is_finite() or good < 0:
        raise ValueError("Good quantity cannot be negative")

    if good > planned:
        raise ValueError("Good quantity cannot exceed planned quantity")

    if planned.as_tuple().exponent < -3 or good.as_tuple().exponent < -3:
        raise ValueError("Quantities can have at most 3 decimal places")

    order = ProductionOrder(
        po_id=data["po_id"].strip(),
        item_id=data["item_id"].strip(),
        qty_planned=planned,
        qty_good=good,
        started_at=parse_datetime(data.get("started_at")),
        finished_at=parse_datetime(data.get("finished_at"))
    )

    try:
        db.session.add(order)
        db.session.commit()
        return order

    except IntegrityError:
        db.session.rollback()
        raise ValueError("Production order ID already exists")


def get_all_orders():
    return ProductionOrder.query.order_by(
        ProductionOrder.po_id
    ).all()


def get_order_by_id(po_id):
    order = ProductionOrder.query.filter_by(
        po_id=po_id
    ).first()

    if not order:
        raise ValueError("Production order not found")

    return order


def get_consumptions(po_id):
    get_order_by_id(po_id)

    return GenealogyLink.query.filter_by(
        po_id=po_id,
        link_type="consume"
    ).order_by(
        GenealogyLink.created_at
    ).all()


def record_consumption(po_id, lot_id, quantity, operation_seq=None):
    order = get_order_by_id(po_id)

    if not lot_id:
        raise ValueError("Lot ID is required")

    try:
        qty = Decimal(str(quantity))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Consumption quantity must be a valid number")

    if not qty.is_finite() or qty <= 0:
        raise ValueError("Consumption quantity must be greater than zero")

    if qty.as_tuple().exponent < -3:
        raise ValueError("Consumption quantity can have at most 3 decimal places")

    if operation_seq is not None:
        if isinstance(operation_seq, bool) or not isinstance(operation_seq, int):
            raise ValueError("Operation sequence must be an integer")

        if operation_seq <= 0:
            raise ValueError("Operation sequence must be greater than zero")

    lot = Lot.query.filter_by(lot_id=lot_id).with_for_update().first()

    if not lot:
        raise ValueError("Lot not found")

    if lot.status == "hold":
        raise ValueError("Held lots cannot be consumed")

    if lot.status == "consumed":
        raise ValueError("Consumed lots cannot be consumed again")

    if lot.status not in ("available", "released"):
        raise ValueError("Lot is not available for consumption")

    available_qty = Decimal(str(lot.quantity))

    if qty > available_qty:
        raise ValueError("Consumption quantity exceeds available lot quantity")

    try:
        remaining_qty = available_qty - qty
        lot.quantity = remaining_qty

        if remaining_qty == 0:
            lot.status = "consumed"

        link = GenealogyLink(
            link_type="consume",
            parent_lot_id=lot.lot_id,
            child_lot_id=None,
            po_id=order.po_id,
            operation_seq=operation_seq,
            qty=qty
        )

        db.session.add(link)
        db.session.commit()

        return link

    except Exception:
        db.session.rollback()
        raise
