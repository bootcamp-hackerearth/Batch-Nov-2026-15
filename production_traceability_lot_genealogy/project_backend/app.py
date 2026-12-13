
import uuid
from decimal import Decimal, InvalidOperation

from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError

from config import Config
from models import db, Lot, GenealogyLink


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


VALID_UNITS = {
    "kg": "kg",
    "g": "g",
    "piece": "piece",
    "pieces": "piece",
    "pcs": "piece",
    "litre": "litres",
    "litres": "litres",
    "liter": "litres",
    "liters": "litres",
    "ml": "ml"
}


def validate_quantity(value):
    """Validate a positive quantity with at most 3 decimal places."""

    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity must be a valid number.")

    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if quantity.as_tuple().exponent < -3:
        raise ValueError("Quantity supports a maximum of 3 decimal places.")

    if quantity >= Decimal("1000000000"):
        raise ValueError("Quantity exceeds the allowed limit.")

    return quantity


def generate_child_lot_number(item_id, supplier_id):
    """Generate a unique child lot number."""

    while True:
        lot_number = "CH-" + uuid.uuid4().hex[:8].upper()

        existing = Lot.query.filter_by(
            item_id=item_id,
            supplier_id=supplier_id,
            lot_number=lot_number
        ).first()

        if existing is None:
            return lot_number


@app.route("/")
def home():
    return "Production Traceability API is running!"


# --------------------------------------------------
# POST /api/v1/lots
# CREATE LOT
# --------------------------------------------------

@app.route("/api/v1/lots", methods=["POST"])
def create_lot():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    required_fields = [
        "item_id",
        "lot_number",
        "quantity",
        "unit",
        "supplier_id",
        "supplier_lot_no"
    ]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": f"{field} is required."
            }), 422

    try:
        item_id = str(data["item_id"]).strip().upper()
        lot_number = str(data["lot_number"]).strip().upper()
        supplier_id = str(data["supplier_id"]).strip().upper()
        supplier_lot_no = str(data["supplier_lot_no"]).strip().upper()
        unit_input = str(data["unit"]).strip().lower()

        if not all([
            item_id,
            lot_number,
            supplier_id,
            supplier_lot_no
        ]):
            raise ValueError("All fields are mandatory.")

        if unit_input not in VALID_UNITS:
            raise ValueError("Invalid unit.")

        unit = VALID_UNITS[unit_input]
        quantity = validate_quantity(data["quantity"])

        # Check duplicate lot number
        duplicate = Lot.query.filter_by(
            item_id=item_id,
            supplier_id=supplier_id,
            lot_number=lot_number
        ).first()

        if duplicate:
            return jsonify({
                "error": "Duplicate lot number for this item and supplier."
            }), 422

        lot = Lot(
            item_id=item_id,
            lot_number=lot_number,
            quantity=quantity,
            unit=unit,
            supplier_id=supplier_id,
            supplier_lot_no=supplier_lot_no
        )

        db.session.add(lot)
        db.session.commit()

        return jsonify({
            "lot_id": lot.lot_id
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Duplicate lot number for this item and supplier."
        }), 422


# --------------------------------------------------
# POST /api/v1/lots/<lot_id>/split
# SPLIT LOT
# --------------------------------------------------

@app.route("/api/v1/lots/<string:lot_id>/split", methods=["POST"])
def split_lot(lot_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    parts = data.get("parts")

    if not isinstance(parts, list) or len(parts) < 2:
        return jsonify({
            "error": "At least two child lot quantities are required."
        }), 422

    parent = db.session.get(Lot, lot_id)

    if parent is None:
        return jsonify({
            "error": "Parent lot not found."
        }), 404

    if parent.status == "hold":
        return jsonify({
            "error": "A lot on hold cannot be split."
        }), 409

    if parent.status != "available":
        return jsonify({
            "error": "Only available lots can be split."
        }), 409

    try:
        child_quantities = []

        for part in parts:

            if not isinstance(part, dict) or "quantity" not in part:
                raise ValueError(
                    "Each part must contain a quantity."
                )

            quantity = validate_quantity(part["quantity"])
            child_quantities.append(quantity)

        total_quantity = sum(
            child_quantities,
            Decimal("0")
        )

        if total_quantity != Decimal(str(parent.quantity)):
            return jsonify({
                "error": (
                    "Sum of child quantities must equal "
                    "the parent lot quantity."
                ),
                "parent_quantity": str(parent.quantity),
                "children_total": str(total_quantity)
            }), 422

        new_lots = []
        genealogy_links = []

        for quantity in child_quantities:

            child_lot = Lot(
                item_id=parent.item_id,
                lot_number=generate_child_lot_number(
                    parent.item_id,
                    parent.supplier_id
                ),
                quantity=quantity,
                unit=parent.unit,
                supplier_id=parent.supplier_id,
                supplier_lot_no=parent.supplier_lot_no,
                status="available"
            )

            db.session.add(child_lot)
            db.session.flush()

            new_lots.append(child_lot)

            link = GenealogyLink(
                link_type="split",
                parent_lot_id=parent.lot_id,
                child_lot_id=child_lot.lot_id,
                qty=quantity
            )

            genealogy_links.append(link)

        db.session.add_all(genealogy_links)

        # Update parent after creating all child lots
        parent.quantity = Decimal("0")
        parent.status = "consumed"

        db.session.commit()

        return jsonify({
            "child_lot_ids": [
                lot.lot_id for lot in new_lots
            ]
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Unable to create child lots due to a database constraint."
        }), 422


if __name__ == "__main__":

    with app.app_context():
        db.create_all()
        print("Tables created successfully!")

    app.run(debug=True)
