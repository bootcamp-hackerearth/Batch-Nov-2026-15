
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import IntegrityError

from extensions import db
from models.lot import Lot
from models.genealogy_link import GenealogyLink


def add_lot(data):
    """Create a new lot."""

    required_fields = [
        "item_id",
        "lot_number",
        "quantity",
        "unit",
        "supplier_id"
    ]

    for field in required_fields:
        if not data.get(field):
            raise ValueError("{} is required".format(field))

    try:
        quantity = Decimal(str(data["quantity"]))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Quantity must be a valid number")

    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    if quantity.as_tuple().exponent < -3:
        raise ValueError("Quantity can have at most 3 decimal places")

    lot = Lot(
        item_id=data["item_id"].strip(),
        lot_number=data["lot_number"].strip(),
        quantity=quantity,
        unit=data["unit"].strip(),
        supplier_id=data["supplier_id"].strip(),
        supplier_lot_no=data.get("supplier_lot_no")
    )

    try:
        db.session.add(lot)
        db.session.commit()
        return lot

    except IntegrityError:
        db.session.rollback()
        raise ValueError(
            "A lot with this item, supplier and lot number already exists"
        )


def get_all_lots():
    """Retrieve all lots."""

    return Lot.query.order_by(Lot.received_at.desc()).all()


def get_lot_by_id(lot_id):
    """Retrieve a lot by ID."""

    lot = Lot.query.filter_by(lot_id=lot_id).first()

    if not lot:
        raise ValueError("Lot not found")

    return lot


def search_lots(search_term):
    """Search lots by lot number, item ID or supplier ID."""

    if not search_term or not search_term.strip():
        raise ValueError("Search term is required")

    search_term = search_term.strip()

    return Lot.query.filter(
        db.or_(
            Lot.lot_number.ilike("%{}%".format(search_term)),
            Lot.item_id.ilike("%{}%".format(search_term)),
            Lot.supplier_id.ilike("%{}%".format(search_term))
        )
    ).all()


def split_lot(lot_id, child_lots, reason=None):
    """Split one parent lot into multiple child lots."""

    if not isinstance(child_lots, list) or len(child_lots) < 2:
        raise ValueError("At least two child lots are required")

    parent = get_lot_by_id(lot_id)

    if parent.status == "hold":
        raise ValueError("Held lots cannot be split")

    if parent.status == "consumed":
        raise ValueError("Consumed lots cannot be split")

    quantities = []

    for child in child_lots:
        try:
            qty = Decimal(str(child["quantity"]))
        except (KeyError, InvalidOperation, TypeError, ValueError):
            raise ValueError("Each child lot must have a valid quantity")

        if not qty.is_finite() or qty <= 0:
            raise ValueError("Child quantities must be positive")

        if qty.as_tuple().exponent < -3:
            raise ValueError("Child quantities can have at most 3 decimal places")

        quantities.append(qty)

    if sum(quantities, Decimal("0")) != Decimal(str(parent.quantity)):
        raise ValueError("Child quantities must equal parent quantity")

    new_lots = []

    try:
        for child_data, qty in zip(child_lots, quantities):
            required = [
                "lot_number",
                "item_id",
                "unit",
                "supplier_id"
            ]

            for field in required:
                if not child_data.get(field):
                    raise ValueError("{} is required for each child lot".format(field))

            if child_data["item_id"].strip() != parent.item_id:
                raise ValueError("Child lot must have the same item ID")

            if child_data["supplier_id"].strip() != parent.supplier_id:
                raise ValueError("Child lot must have the same supplier")

            if child_data["unit"].strip() != parent.unit:
                raise ValueError("Child lot must have the same unit")

            child_lot = Lot(
                item_id=parent.item_id,
                lot_number=child_data["lot_number"].strip(),
                quantity=qty,
                unit=parent.unit,
                supplier_id=parent.supplier_id,
                supplier_lot_no=child_data.get("supplier_lot_no"),
                status="available"
            )

            db.session.add(child_lot)
            db.session.flush()

            link = GenealogyLink(
                link_type="split",
                parent_lot_id=parent.lot_id,
                child_lot_id=child_lot.lot_id,
                qty=qty,
                reason=reason
            )

            db.session.add(link)
            new_lots.append(child_lot)

        parent.status = "consumed"

        db.session.commit()
        return new_lots

    except Exception:
        db.session.rollback()
        raise


def merge_lots(lot_ids, new_lot_number, reason=None):
    """Merge multiple lots into one new lot."""

    if not isinstance(lot_ids, list) or len(lot_ids) < 2:
        raise ValueError("At least two lots are required for merging")

    if not new_lot_number or not new_lot_number.strip():
        raise ValueError("New lot number is required")

    lots = []

    for lot_id in lot_ids:
        lot = get_lot_by_id(lot_id)

        if lot.status == "hold":
            raise ValueError("Held lots cannot be merged")

        if lot.status == "consumed":
            raise ValueError("Consumed lots cannot be merged")

        if lot.status != "available" and lot.status != "released":
            raise ValueError("Only available or released lots can be merged")

        lots.append(lot)

    if len(set(lot_ids)) != len(lot_ids):
        raise ValueError("Duplicate lot IDs are not allowed")

    first_lot = lots[0]

    for lot in lots[1:]:
        if lot.item_id != first_lot.item_id:
            raise ValueError("All lots must belong to the same item")

        if lot.supplier_id != first_lot.supplier_id:
            raise ValueError("All lots must belong to the same supplier")

        if lot.unit != first_lot.unit:
            raise ValueError("All lots must have the same unit")

    total_quantity = sum(
        (Decimal(str(lot.quantity)) for lot in lots),
        Decimal("0")
    )

    merged_lot = Lot(
        item_id=first_lot.item_id,
        lot_number=new_lot_number.strip(),
        quantity=total_quantity,
        unit=first_lot.unit,
        supplier_id=first_lot.supplier_id,
        status="available"
    )

    try:
        db.session.add(merged_lot)
        db.session.flush()

        for lot in lots:
            link = GenealogyLink(
                link_type="merge",
                parent_lot_id=lot.lot_id,
                child_lot_id=merged_lot.lot_id,
                qty=lot.quantity,
                reason=reason
            )

            db.session.add(link)
            lot.status = "consumed"

        db.session.commit()
        return merged_lot

    except IntegrityError:
        db.session.rollback()
        raise ValueError("Merged lot number already exists for this item and supplier")

    except Exception:
        db.session.rollback()
        raise
