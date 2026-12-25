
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


def serialize_lot(lot):
    return {
        "lot_id": lot.lot_id,
        "item_id": lot.item_id,
        "lot_number": lot.lot_number,
        "quantity": str(lot.quantity),
        "unit": lot.unit,
        "status": lot.status,
        "supplier_id": lot.supplier_id,
        "supplier_lot_no": lot.supplier_lot_no,
        "received_at": (
            lot.received_at.isoformat()
            if lot.received_at else None
        )
    }


def get_pagination_params():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 50))
    except ValueError:
        raise ValidationError(
            "page and per_page must be valid integers"
        )

    if page < 1:
        raise ValidationError("page must be at least 1")

    if per_page < 1 or per_page > 100:
        raise ValidationError(
            "page must be between 1 and 100"
        )

    return page, per_page


def paginate_lots(query, page, per_page):
    total = query.count()

    lots = (
        query
        .order_by(DBLot.received_at.desc(), DBLot.lot_id.asc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    total_pages = (total + per_page - 1) // per_page

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "lots": [serialize_lot(lot) for lot in lots]
    }


@lots_bp.route("/", methods=["GET"], strict_slashes=False)
def get_all_lots_api():
    try:
        page, per_page = get_pagination_params()

        with SessionLocal() as session:
            query = session.query(DBLot)
            result = paginate_lots(query, page, per_page)

            return jsonify(result), 200

    except ValidationError as error:
        return jsonify(error.to_dict()), 422


@lots_bp.route("/search", methods=["GET"], strict_slashes=False)
def search_lots_api():
    try:
        page, per_page = get_pagination_params()

        search_fields = [
            "lot_id",
            "lot_number",
            "item_id",
            "supplier_id",
            "supplier_lot_no"
        ]

        filters = {}

        for field in search_fields:
            value = request.args.get(field)

            if value is not None:
                value = value.strip()

                if not value:
                    raise ValidationError(
                        f"{field} cannot be empty"
                    )

                filters[field] = value

        if not filters:
            raise ValidationError(
                "provide at least one search parameter"
            )

        with SessionLocal() as session:
            query = session.query(DBLot)

            for field, value in filters.items():
                query = query.filter(
                    getattr(DBLot, field) == value
                )

            result = paginate_lots(query, page, per_page)

            return jsonify(result), 200

    except ValidationError as error:
        return jsonify(error.to_dict()), 422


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
                    "duplicate lot number for item and supplier"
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
                    "duplicate lot number for item and supplier"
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

    if not isinstance(parts, list) or len(parts) > 10:
        error = ValidationError("a split can have at most ten parts")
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


@lots_bp.route("/merge", methods=["POST"])
def merge_lots_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        lot_ids = data.get("lot_ids")

        if not isinstance(lot_ids, list) or len(lot_ids) < 2:
            raise ValidationError(
                "at least two lot IDs are required"
            )

        if any(not isinstance(lot_id, str) or not lot_id.strip()
               for lot_id in lot_ids):
            raise ValidationError("every lot ID must be a non-empty string")

        if len(set(lot_ids)) != len(lot_ids):
            raise ValidationError("duplicate lot IDs are not allowed")

        new_lot_number = clean_text(
            data.get("new_lot_number"), "new_lot_number"
        )

        with SessionLocal() as session:

            # 1. Find and lock all source lots.
            source_lots = (
                session.query(DBLot)
                .filter(DBLot.lot_id.in_(lot_ids))
                .with_for_update()
                .all()
            )

            if len(source_lots) != len(lot_ids):
                raise NotFoundError("one or more source lots were not found")

            # 2. Check source lot eligibility.
            for lot in source_lots:
                if lot.status not in ("available", "released"):
                    raise ConflictError(
                        f"lot {lot.lot_number!r} cannot be merged "
                        f"because its status is {lot.status!r}"
                    )

                if lot.quantity <= 0:
                    raise ConflictError(
                        f"lot {lot.lot_number!r} has no quantity to merge"
                    )

            # 3. All lots must have the same item and unit.
            first_lot = source_lots[0]

            for lot in source_lots[1:]:
                if lot.item_id != first_lot.item_id:
                    raise ValidationError(
                        "all lots must have the same item_id"
                    )

                if lot.unit != first_lot.unit:
                    raise ValidationError(
                        "all lots must have the same unit"
                    )

                if lot.status != first_lot.status:
                    raise ValidationError(
                        "all lots must have the same status"
                    )

            # 4. Calculate the merged quantity.
            total_quantity = sum(
                (lot.quantity for lot in source_lots),
                Decimal("0.000")
            )

            # Preserve supplier information only when unambiguous.
            supplier_ids = {lot.supplier_id for lot in source_lots}
            supplier_lot_numbers = {
                lot.supplier_lot_no for lot in source_lots
            }

            merged_supplier_id = (
                first_lot.supplier_id
                if len(supplier_ids) == 1 else None
            )

            merged_supplier_lot_no = (
                first_lot.supplier_lot_no
                if len(supplier_lot_numbers) == 1 else None
            )

            # 5. Check for a duplicate new lot number.
            duplicate_query = session.query(DBLot).filter(
                DBLot.item_id == first_lot.item_id,
                DBLot.lot_number == new_lot_number
            )

            if merged_supplier_id is None:
                duplicate_query = duplicate_query.filter(
                    DBLot.supplier_id.is_(None)
                )
            else:
                duplicate_query = duplicate_query.filter(
                    DBLot.supplier_id == merged_supplier_id
                )

            if duplicate_query.first():
                raise ValidationError(
                    "new lot number already exists for this item "
                    "and supplier"
                )

            # 6. Create the merged lot.
            now = datetime.now(timezone.utc)
            merged_lot_id = str(uuid4())

            merged_lot = DBLot(
                lot_id=merged_lot_id,
                item_id=first_lot.item_id,
                lot_number=new_lot_number,
                quantity=total_quantity,
                unit=first_lot.unit,
                status=first_lot.status,
                supplier_id=merged_supplier_id,
                supplier_lot_no=merged_supplier_lot_no,
                received_at=now
            )

            session.add(merged_lot)
            session.flush()

            # 7. Create genealogy links and consume source lots.
            for lot in source_lots:
                original_quantity = lot.quantity

                link = DBGenealogyLink(
                    link_id=str(uuid4()),
                    link_type="merge",
                    parent_lot_id=lot.lot_id,
                    child_lot_id=merged_lot_id,
                    qty=original_quantity,
                    created_at=now
                )

                session.add(link)

                lot.quantity = Decimal("0.000")
                lot.status = "consumed"

            # 8. Save everything together.
            session.commit()

            return jsonify({
                "merged_lot_id": merged_lot_id,
                "lot_number": new_lot_number,
                "quantity": str(total_quantity),
                "unit": merged_lot.unit,
                "source_lot_ids": lot_ids
            }), 201

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404
