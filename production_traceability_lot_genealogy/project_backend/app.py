import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError

from config import Config
from models import (
    db,
    Lot,
    GenealogyLink,
    ProductionOrder,
    Serial,
    Shipment,
    ShipmentLine,
)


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


# --------------------------------------------------
# COMMON VALIDATION
# --------------------------------------------------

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


def calculate_check_digit(serial_without_check):
    """Calculate serial check digit using sum of digits modulo 10."""

    digits = [
        int(char)
        for char in serial_without_check
        if char.isdigit()
    ]

    return str(sum(digits) % 10)


def validate_serial(serial_no):
    """Validate serial format and check digit."""

    parts = serial_no.split("-")

    if len(parts) != 4:
        raise ValueError("Invalid serial number format.")

    product_code, date_part, sequence, check_digit = parts

    if len(product_code) != 4 or not product_code.isalnum():
        raise ValueError("Invalid product code in serial number.")

    if len(date_part) != 8 or not date_part.isdigit():
        raise ValueError("Invalid serial date.")

    try:
        datetime.strptime(date_part, "%Y%m%d")
    except ValueError:
        raise ValueError("Invalid serial date.")

    if len(sequence) != 6 or not sequence.isdigit():
        raise ValueError("Invalid serial sequence.")

    if len(check_digit) != 1 or not check_digit.isdigit():
        raise ValueError("Invalid serial check digit.")

    expected_digit = calculate_check_digit(
        "-".join(parts[:3])
    )

    if check_digit != expected_digit:
        raise ValueError("Invalid serial check digit (R-08).")


def get_json_object():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None

    return data


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():
    return "Production Traceability API is running!"


# --------------------------------------------------
# POST /api/v1/lots
# CREATE LOT
# --------------------------------------------------

@app.route("/api/v1/lots", methods=["POST"])
def create_lot():

    data = get_json_object()

    if data is None:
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
        return jsonify({"error": str(error)}), 422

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

    data = get_json_object()

    if data is None:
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
        return jsonify({"error": "Parent lot not found."}), 404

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

            child_quantities.append(
                validate_quantity(part["quantity"])
            )

        total_quantity = sum(child_quantities, Decimal("0"))

        if total_quantity != Decimal(str(parent.quantity)):
            return jsonify({
                "error": "Sum of child quantities must equal parent quantity.",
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

            genealogy_links.append(
                GenealogyLink(
                    link_type="split",
                    parent_lot_id=parent.lot_id,
                    child_lot_id=child_lot.lot_id,
                    qty=quantity
                )
            )

        db.session.add_all(genealogy_links)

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
        return jsonify({"error": str(error)}), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Unable to create child lots."
        }), 422


# --------------------------------------------------
# API 1
# POST /api/v1/production-orders/<po_id>/consume
# RECORD MATERIAL CONSUMPTION
# --------------------------------------------------

@app.route(
    "/api/v1/production-orders/<string:po_id>/consume",
    methods=["POST"]
)
def consume_material(po_id):

    data = get_json_object()

    if data is None:
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    required_fields = ["lot_id", "operation_seq", "qty"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": f"{field} is required."
            }), 422

    po = db.session.get(ProductionOrder, po_id)

    if po is None:
        return jsonify({
            "error": "Production order not found."
        }), 404

    lot = db.session.get(Lot, str(data["lot_id"]).strip())

    if lot is None:
        return jsonify({
            "error": "Lot not found."
        }), 404

    if lot.status == "hold":
        return jsonify({
            "error": "Cannot consume a lot that is on hold."
        }), 409

    if lot.status not in ("available", "released"):
        return jsonify({
            "error": "Lot is not available for consumption."
        }), 409

    try:
        operation_seq = data["operation_seq"]

        if (
            isinstance(operation_seq, bool)
            or not isinstance(operation_seq, int)
            or operation_seq <= 0
        ):
            raise ValueError(
                "operation_seq must be a positive integer."
            )

        quantity = validate_quantity(data["qty"])

        if lot.item_id != po.item_id:
            raise ValueError(
                "Lot item_id does not match production order item_id."
            )

        available_quantity = Decimal(str(lot.quantity))

        if quantity > available_quantity:
            db.session.rollback()
            return jsonify({
                "error": "Consumption quantity exceeds available quantity.",
                "available_quantity": str(available_quantity)
            }), 422

        lot.quantity = available_quantity - quantity

        if lot.quantity == 0:
            lot.status = "consumed"

        link = GenealogyLink(
            link_type="consume",
            parent_lot_id=lot.lot_id,
            po_id=po.po_id,
            operation_seq=operation_seq,
            qty=quantity
        )

        db.session.add(link)
        db.session.commit()

        return jsonify({
            "link_id": link.link_id
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Unable to record material consumption."
        }), 422


# --------------------------------------------------
# API 2
# POST /api/v1/serials
# REGISTER FINISHED SERIAL
# --------------------------------------------------

@app.route("/api/v1/serials", methods=["POST"])
def register_serial():

    data = get_json_object()

    if data is None:
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    required_fields = ["serial_no", "item_id", "po_id"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": f"{field} is required."
            }), 422

    serial_no = str(data["serial_no"]).strip().upper()
    item_id = str(data["item_id"]).strip().upper()
    po_id = str(data["po_id"]).strip()

    if not serial_no or not item_id or not po_id:
        return jsonify({
            "error": "All fields are mandatory."
        }), 422

    try:
        validate_serial(serial_no)

        po = db.session.get(ProductionOrder, po_id)

        if po is None:
            return jsonify({
                "error": "Production order not found."
            }), 404

        if po.item_id != item_id:
            return jsonify({
                "error": "Item ID does not match production order."
            }), 422

        existing = db.session.get(Serial, serial_no)

        if existing:
            return jsonify({
                "error": "Serial number already exists."
            }), 422

        serial = Serial(
            serial_no=serial_no,
            item_id=item_id,
            po_id=po_id
        )

        db.session.add(serial)
        db.session.commit()

        return jsonify({
            "serial_no": serial.serial_no
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Unable to register serial."
        }), 422


# --------------------------------------------------
# API 3
# POST /api/v1/shipments
# CREATE SHIPMENT
# --------------------------------------------------

@app.route("/api/v1/shipments", methods=["POST"])
def create_shipment():

    data = get_json_object()

    if data is None:
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    required_fields = ["ship_id", "customer_id", "lines"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": f"{field} is required."
            }), 422

    ship_id = str(data["ship_id"]).strip()
    customer_id = str(data["customer_id"]).strip()
    lines = data["lines"]

    if not ship_id or not customer_id:
        return jsonify({
            "error": "ship_id and customer_id cannot be empty."
        }), 422

    if not isinstance(lines, list) or not lines:
        return jsonify({
            "error": "At least one shipment line is required."
        }), 422

    if db.session.get(Shipment, ship_id):
        return jsonify({
            "error": "Shipment ID already exists."
        }), 409

    try:
        shipment = Shipment(
            ship_id=ship_id,
            customer_id=customer_id,
            ship_date=date.today()
        )

        db.session.add(shipment)
        db.session.flush()

        for line in lines:

            if not isinstance(line, dict):
                raise ValueError(
                    "Each shipment line must be a JSON object."
                )

            serial_no = line.get("serial_no")
            lot_id = line.get("lot_id")

            # Exactly one reference is required.
            if bool(serial_no) == bool(lot_id):
                raise ValueError(
                    "Each line must contain either serial_no or lot_id."
                )

            # --------------------------------------
            # SERIAL-BASED SHIPMENT
            # --------------------------------------

            if serial_no:

                serial_no = str(serial_no).strip().upper()

                serial = db.session.get(Serial, serial_no)

                if serial is None:
                    raise ValueError(
                        f"Serial {serial_no} not found."
                    )

                if serial.status != "produced":
                    raise ValueError(
                        f"Serial {serial_no} is not available for shipment."
                    )

                qty = validate_quantity(line.get("qty", 1))

                if qty != Decimal("1"):
                    raise ValueError(
                        "Serial-based shipment quantity must be 1."
                    )

                # Check directly linked genealogy lots for holds.
                links = GenealogyLink.query.filter_by(
                    serial_no=serial_no
                ).all()

                for link in links:

                    linked_lot_ids = [
                        link.parent_lot_id,
                        link.child_lot_id
                    ]

                    for linked_lot_id in linked_lot_ids:

                        if linked_lot_id is None:
                            continue

                        linked_lot = db.session.get(
                            Lot, linked_lot_id
                        )

                        if linked_lot and linked_lot.status == "hold":
                            db.session.rollback()
                            return jsonify({
                                "error": (
                                    f"Serial {serial_no} is linked "
                                    "to a lot on hold."
                                )
                            }), 409

                shipment_line = ShipmentLine(
                    ship_id=ship_id,
                    serial_no=serial_no,
                    qty=qty
                )

                serial.status = "shipped"

            # --------------------------------------
            # LOT-BASED SHIPMENT
            # --------------------------------------

            else:

                lot_id = str(lot_id).strip()

                lot = db.session.get(Lot, lot_id)

                if lot is None:
                    raise ValueError(
                        f"Lot {lot_id} not found."
                    )

                if lot.status == "hold":
                    db.session.rollback()
                    return jsonify({
                        "error": f"Lot {lot_id} is on hold."
                    }), 409

                if lot.status not in ("available", "released"):
                    raise ValueError(
                        f"Lot {lot_id} is not available for shipment."
                    )

                qty = validate_quantity(line.get("qty"))

                available_quantity = Decimal(str(lot.quantity))

                if qty > available_quantity:
                    raise ValueError(
                        f"Shipment quantity exceeds available quantity "
                        f"for lot {lot_id}."
                    )

                lot.quantity = available_quantity - qty

                if lot.quantity == 0:
                    lot.status = "consumed"

                shipment_line = ShipmentLine(
                    ship_id=ship_id,
                    lot_id=lot_id,
                    qty=qty
                )

            db.session.add(shipment_line)

        db.session.commit()

        return jsonify({
            "ship_id": ship_id
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 422

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Unable to create shipment due to a database constraint."
        }), 422



# --------------------------------------------------
# API 4
# GET /api/v1/trace/backward
# BACKWARD TRACE
# --------------------------------------------------

@app.route("/api/v1/trace/backward", methods=["GET"])
def backward_trace():

    serial_no = request.args.get("serial")
    lot_id = request.args.get("lot")

    if bool(serial_no) == bool(lot_id):
        return jsonify({
            "error": "Provide either serial or lot."
        }), 400

    lots_found = {}
    orders_found = {}
    visited_lots = set()

    max_depth = 20
    actual_depth = 0

    # Starting from a serial
    if serial_no:

        serial_no = serial_no.strip().upper()

        serial = db.session.get(Serial, serial_no)

        if serial is None:
            return jsonify({
                "error": "Serial not found."
            }), 404

        initial_po_ids = {serial.po_id}

        # Find genealogy links directly associated with serial
        serial_links = GenealogyLink.query.filter_by(
            serial_no=serial_no
        ).all()

        initial_lot_ids = {
            link.parent_lot_id
            for link in serial_links
            if link.parent_lot_id
        }

        for link in serial_links:
            if link.po_id:
                initial_po_ids.add(link.po_id)

    # Starting from a lot
    else:

        lot_id = lot_id.strip()

        start_lot = db.session.get(Lot, lot_id)

        if start_lot is None:
            return jsonify({
                "error": "Lot not found."
            }), 404

        initial_po_ids = set()
        initial_lot_ids = {lot_id}

    # Find production orders and their consumed lots
    for po_id in initial_po_ids:

        if not po_id:
            continue

        po = db.session.get(ProductionOrder, po_id)

        if po:
            orders_found[po_id] = po

        links = GenealogyLink.query.filter_by(
            po_id=po_id
        ).all()

        for link in links:
            if link.parent_lot_id:
                initial_lot_ids.add(link.parent_lot_id)

    # Backward traversal using BFS
    queue = [
        (current_lot_id, 0)
        for current_lot_id in initial_lot_ids
    ]

    while queue:

        current_lot_id, current_depth = queue.pop(0)

        if current_lot_id in visited_lots:
            continue

        if current_depth > max_depth:
            continue

        visited_lots.add(current_lot_id)
        actual_depth = max(actual_depth, current_depth)

        current_lot = db.session.get(
            Lot,
            current_lot_id
        )

        if current_lot is None:
            continue

        lots_found[current_lot_id] = current_lot

        # Find links where current lot is a child
        links = GenealogyLink.query.filter_by(
            child_lot_id=current_lot_id
        ).all()

        for link in links:

            if link.po_id:
                po = db.session.get(
                    ProductionOrder,
                    link.po_id
                )

                if po:
                    orders_found[po.po_id] = po

            if link.parent_lot_id:
                queue.append((
                    link.parent_lot_id,
                    current_depth + 1
                ))

    return jsonify({
        "lots": [
            {
                "lot_id": lot.lot_id,
                "lot_number": lot.lot_number,
                "item_id": lot.item_id,
                "quantity": str(lot.quantity),
                "unit": lot.unit
            }
            for lot in lots_found.values()
        ],
        "production_orders": [
            {
                "po_id": po.po_id,
                "item_id": po.item_id
            }
            for po in orders_found.values()
        ],
        "depth": actual_depth
    }), 200


# --------------------------------------------------
# API 5
# GET /api/v1/trace/forward
# FORWARD TRACE
# --------------------------------------------------

@app.route("/api/v1/trace/forward", methods=["GET"])
def forward_trace():

    lot_id = request.args.get("lot")

    if not lot_id or not lot_id.strip():
        return jsonify({
            "error": "lot parameter is required."
        }), 400

    lot_id = lot_id.strip()

    start_lot = db.session.get(Lot, lot_id)

    if start_lot is None:
        return jsonify({
            "error": "Lot not found."
        }), 404

    lots_found = {}
    orders_found = {}
    serials_found = {}
    shipments_found = {}
    customers_found = {}

    visited_lots = set()
    queue = [lot_id]

    # Forward traversal through genealogy
    while queue:

        current_lot_id = queue.pop(0)

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)

        current_lot = db.session.get(
            Lot,
            current_lot_id
        )

        if current_lot is None:
            continue

        lots_found[current_lot_id] = current_lot

        # Find genealogy links where this lot is a parent
        links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id
        ).all()

        for link in links:

            # Find production orders
            if link.po_id:

                po = db.session.get(
                    ProductionOrder,
                    link.po_id
                )

                if po:
                    orders_found[po.po_id] = po

            # Find child lots
            if link.child_lot_id:

                queue.append(link.child_lot_id)

            # Find directly linked serials
            if link.serial_no:

                serial = db.session.get(
                    Serial,
                    link.serial_no
                )

                if serial:
                    serials_found[serial.serial_no] = serial

    # Find serials created from the affected production orders
    for po_id in orders_found:

        serials = Serial.query.filter_by(
            po_id=po_id
        ).all()

        for serial in serials:
            serials_found[serial.serial_no] = serial

    # Find shipments containing affected lots or serials
    shipment_lines = ShipmentLine.query.all()

    affected_ship_ids = set()

    for line in shipment_lines:

        if (
            line.lot_id in lots_found
            or line.serial_no in serials_found
        ):
            affected_ship_ids.add(line.ship_id)

    # Find shipment and customer details
    for ship_id in affected_ship_ids:

        shipment = db.session.get(
            Shipment,
            ship_id
        )

        if shipment is None:
            continue

        shipments_found[ship_id] = shipment

        customers_found[shipment.customer_id] = {
    "customer_id": shipment.customer_id
}

    return jsonify({

        "production_orders": [
            {
                "po_id": po.po_id,
                "item_id": po.item_id
            }
            for po in orders_found.values()
        ],

        "serials": [
            {
                "serial_no": serial.serial_no,
                "item_id": serial.item_id,
                "po_id": serial.po_id,
                "status": serial.status
            }
            for serial in serials_found.values()
        ],

        "shipments": [
            {
                "ship_id": shipment.ship_id,
                "customer_id": shipment.customer_id,
                "ship_date": str(shipment.ship_date)
            }
            for shipment in shipments_found.values()
        ],

        "customers": list(customers_found.values())

    }), 200

@app.route(
    "/api/v1/lots/<string:lot_id>/hold",
    methods=["POST"]
)
def place_lot_on_hold(lot_id):

    data = get_json_object()

    if data is None:
        return jsonify({"error": "Valid JSON object is required."}), 400

    reason = data.get("reason")

    if not isinstance(reason, str) or not reason.strip():
        return jsonify({"error": "Reason is required."}), 422

    lot = db.session.get(Lot, lot_id)

    if lot is None:
        return jsonify({"error": "Lot not found."}), 404

    if lot.status == "consumed":
        return jsonify({"error": "Consumed lot cannot be placed on hold."}), 409

    if lot.status == "hold":
        return jsonify({"error": "Lot is already on hold."}), 409

    lot.status = "hold"
    db.session.commit()

    return jsonify({"status": lot.status}), 200

@app.route("/api/v1/recall-scope", methods=["GET"])
def recall_scope():

    lot_number = request.args.get("lot_number")

    if not lot_number or not lot_number.strip():
        return jsonify({
            "error": "lot_number is required."
        }), 400

    # Find original lot
    start_lot = Lot.query.filter_by(
        lot_number=lot_number.strip()
    ).first()

    if start_lot is None:
        return jsonify({
            "error": "Lot not found."
        }), 404

    affected_lots = {}
    affected_serials = {}
    affected_orders = {}

    visited = set()
    queue = [start_lot.lot_id]

    # Forward genealogy traversal
    while queue:

        current_lot_id = queue.pop(0)

        if current_lot_id in visited:
            continue

        visited.add(current_lot_id)

        lot = db.session.get(Lot, current_lot_id)

        if lot is None:
            continue

        affected_lots[current_lot_id] = lot

        links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id
        ).all()

        for link in links:

            if link.child_lot_id:
                queue.append(link.child_lot_id)

            if link.po_id:
                affected_orders[link.po_id] = True

            if link.serial_no:
                serial = db.session.get(
                    Serial, link.serial_no
                )

                if serial:
                    affected_serials[serial.serial_no] = serial

    # Find serials created from affected production orders
    for po_id in affected_orders:

        serials = Serial.query.filter_by(
            po_id=po_id
        ).all()

        for serial in serials:
            affected_serials[serial.serial_no] = serial

    # Find shipments containing affected lots or serials
    shipment_lines = ShipmentLine.query.all()

    affected_shipments = {}
    affected_customers = {}

    for line in shipment_lines:

        if (
            line.lot_id in affected_lots
            or line.serial_no in affected_serials
        ):

            shipment = db.session.get(
                Shipment, line.ship_id
            )

            if shipment:
                affected_shipments[shipment.ship_id] = shipment

                affected_customers[shipment.customer_id] = {
                    "customer_id": shipment.customer_id
                }

    # Calculate remaining stock
    in_stock_qty = sum(
        (
            lot.quantity
            for lot in affected_lots.values()
            if lot.status in ("available", "released", "hold")
        ),
        Decimal("0")
    )

    return jsonify({

        "serials": [
            {
                "serial_no": serial.serial_no,
                "item_id": serial.item_id,
                "status": serial.status
            }
            for serial in affected_serials.values()
        ],

        "shipments": [
            {
                "ship_id": shipment.ship_id,
                "customer_id": shipment.customer_id,
                "ship_date": str(shipment.ship_date)
            }
            for shipment in affected_shipments.values()
        ],

        "customers": list(affected_customers.values()),

        "in_stock_qty": float(in_stock_qty)

    }), 200

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    with app.app_context():
        db.create_all()
        print("Tables created successfully!")

    app.run(debug=True)
