
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4
from sqlalchemy.exc import IntegrityError
from flask import Blueprint, jsonify, request

from traceability.database.connection import SessionLocal
from traceability.database.models import (
    Lot as DBLot,
    GenealogyLink as DBGenealogyLink,
)
from traceability.errors import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from traceability.validation import clean_text, to_quantity


lots_bp = Blueprint(
    "lots",
    __name__,
    url_prefix="/api/v1/lots"
)


@lots_bp.route("/", methods=["POST"], strict_slashes=False)
def create_lot_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        item_id = clean_text(data.get("item_id"), "item_id")
        lot_number = clean_text(data.get("lot_number"), "lot_number")
        quantity = to_quantity(data.get("quantity"), "quantity")
        unit = clean_text(data.get("unit"), "unit")

        supplier_id = clean_text(
            data.get("supplier_id"), "supplier_id", required=False
        )
        supplier_lot_no = clean_text(
            data.get("supplier_lot_no"), "supplier_lot_no", required=False
        )

        with SessionLocal() as session:
            duplicate_query = session.query(DBLot).filter(
                DBLot.item_id == item_id,
                DBLot.lot_number == lot_number
            )

            if supplier_id is None:
                duplicate_query = duplicate_query.filter(
                    DBLot.supplier_id.is_(None)
                )
            else:
                duplicate_query = duplicate_query.filter(
                    DBLot.supplier_id == supplier_id
                )

            if duplicate_query.first():
                raise ValidationError(
                    "duplicate lot_number for item and supplier"
                )

            lot = DBLot(
                lot_id=str(uuid4()),
                item_id=item_id,
                lot_number=lot_number,
                quantity=quantity,
                unit=unit,
                status="available",
                supplier_id=supplier_id,
                supplier_lot_no=supplier_lot_no,
                received_at=datetime.now(timezone.utc)
            )

            session.add(lot)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValidationError(
                    "duplicate lot_number for item and supplier"
                )

            return jsonify({"lot_id": lot.lot_id}), 201 

    except ValidationError as error:
        return jsonify(error.to_dict()), 422


@lots_bp.route("/<string:lot_id>/split", methods=["POST"])
def split_lot_api(lot_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    parts = data.get("parts")

    if not isinstance(parts, list) or len(parts) < 2:
        error = ValidationError("a split needs at least two parts")
        return jsonify(error.to_dict()), 422

    try:
        with SessionLocal() as session:

            # 1. Find the parent lot.
            parent = session.get(DBLot, lot_id)

            if parent is None:
                raise NotFoundError("lot not found")

            # 2. Check whether the parent can be split.
            if parent.status == "hold":
                raise ConflictError(
                    f"lot {parent.lot_number!r} is on hold and cannot be split",
                    details={"lot_id": parent.lot_id}
                )

            if parent.status == "consumed":
                raise ConflictError(
                    "consumed lot cannot be split"
                )

            # 3. Validate child quantities and generate child lot numbers.
            quantities = []
            child_numbers = []

            for index, part in enumerate(parts, start=1):
                if not isinstance(part, dict):
                    raise ValidationError(
                        f"part {index} must be an object"
                    )

                quantity = to_quantity(
                    part.get("quantity"),
                    f"parts[{index}].quantity"
                )
                quantities.append(quantity)

                child_numbers.append(
                    f"{parent.lot_number}-{index}"
                )

            # 4. Ensure the child quantities equal the parent quantity.
            total = sum(quantities, Decimal("0"))

            if total != parent.quantity:
                raise ValidationError(
                    "sum of parts not equal to parent quantity",
                    details={
                        "sum": str(total),
                        "parent_quantity": str(parent.quantity)
                    }
                )

            # 5. Check that generated child lot numbers are not duplicates.
            if len(set(child_numbers)) != len(child_numbers):
                raise ValidationError(
                    "child lot numbers must be unique"
                )

            for number in child_numbers:
                duplicate_query = session.query(DBLot).filter(
                    DBLot.item_id == parent.item_id,
                    DBLot.lot_number == number
                )

                if parent.supplier_id is None:
                    duplicate_query = duplicate_query.filter(
                        DBLot.supplier_id.is_(None)
                    )
                else:
                    duplicate_query = duplicate_query.filter(
                        DBLot.supplier_id == parent.supplier_id
                    )

                if duplicate_query.first():
                    raise ValidationError(
                        f"lot_number {number!r} already exists "
                        "for this item and supplier"
                    )

            # 6. Create all child lots and genealogy links.
            child_lot_ids = []
            now = datetime.now(timezone.utc)

            child_status = (
                "released" if parent.status == "released" else "available"
            )


            for quantity, number in zip(quantities, child_numbers):
                child_id = str(uuid4())

                child = DBLot(
                    lot_id=child_id,
                    item_id=parent.item_id,
                    lot_number=number,
                    quantity=quantity,
                    unit=parent.unit,
                    status=child_status,
                    supplier_id=parent.supplier_id,
                    supplier_lot_no=parent.supplier_lot_no,
                    received_at=parent.received_at
                )

                # Insert the child lot first so its ID exists in the database.
                session.add(child)
                session.flush()

                # Now create the genealogy relationship.
                link = DBGenealogyLink(
                    link_id=str(uuid4()),
                    link_type="split",
                    parent_lot_id=parent.lot_id,
                    child_lot_id=child_id,
                    qty=quantity,
                    created_at=now
                )

                session.add(link)
                child_lot_ids.append(child_id)


            # 7. Mark the parent as consumed.
            parent.quantity = Decimal("0.000")
            parent.status = "consumed"

            # 8. Save everything in one transaction.
            session.commit()

            return jsonify({
                "child_lot_ids": child_lot_ids
            }), 201
    
    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404



@lots_bp.route("/<string:lot_id>/hold", methods=["POST"])
def place_hold_api(lot_id):
    data = request.get_json(silent=True)

    if data is None:
        data = {}

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        reason = clean_text(
            data.get("reason"), "reason", required=False
        )

        with SessionLocal() as session:
            lot = session.get(DBLot, lot_id)

            if lot is None:
                raise NotFoundError("lot not found")

            if lot.status == "consumed":
                raise ConflictError(
                    "consumed lot cannot be put on hold"
                )

            lot.status = "hold"
            session.commit()

            return jsonify({"status": "hold"}), 200

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404


@lots_bp.route("/<string:lot_id>/release", methods=["POST"])
def release_hold_api(lot_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        quality_approval_ref = clean_text(
            data.get("quality_approval_ref"),
            "quality_approval_ref"
        )

        with SessionLocal() as session:
            lot = session.get(DBLot, lot_id)

            if lot is None:
                raise NotFoundError("lot not found")

            if lot.status != "hold":
                raise ConflictError(
                    "lot is not on hold"
                )

            lot.status = "released"
            session.commit()

            return jsonify({"status": "released"}), 200

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404

