
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from flask import Blueprint, jsonify, request

from traceability.database.connection import SessionLocal
from traceability.database.models import (
    ProductionOrder as DBProductionOrder,
    Lot as DBLot,
    GenealogyLink as DBGenealogyLink,
)
from traceability.errors import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from traceability.validation import (
    clean_text,
    to_quantity,
    to_operation_seq,
)


production_orders_bp = Blueprint(
    "production_orders",
    __name__,
    url_prefix="/api/v1/production-orders"
)
@production_orders_bp.route("/", methods=["GET"])
def get_production_orders_api():
    with SessionLocal() as session:
        production_orders = session.query(DBProductionOrder).all()

        result = []

        for po in production_orders:
            result.append({
                "po_id": po.po_id,
                "item_id": po.item_id,
                "qty_planned": float(po.qty_planned),
                "qty_good": float(po.qty_good)
            })

        return jsonify(result), 200

@production_orders_bp.route(
    "/<string:po_id>/consume",
    methods=["POST"]
)
def consume_lot_api(po_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError(
            "request body must be a JSON object"
        )
        return jsonify(error.to_dict()), 422

    try:
        po_id = clean_text(po_id, "po_id")
        lot_id = clean_text(data.get("lot_id"), "lot_id")
        operation_seq = to_operation_seq(
            data.get("operation_seq")
        )
        qty = to_quantity(data.get("qty"), "qty")

        with SessionLocal() as session:

            # 1. Find the production order.
            production_order = session.get(
                DBProductionOrder, po_id
            )

            if production_order is None:
                raise NotFoundError(
                    "production order not found"
                )

            # 2. Find and lock the material lot.
            lot = (
                session.query(DBLot)
                .filter(DBLot.lot_id == lot_id)
                .with_for_update()
                .first()
            )

            if lot is None:
                raise NotFoundError("lot not found")

            # 3. Reject lots that are on hold.
            if lot.status == "hold":
                raise ConflictError(
                    f"lot {lot.lot_number!r} is on hold",
                    details={"lot_id": lot.lot_id}
                )

            if lot.status == "consumed":
                raise ConflictError(
                    "consumed lot cannot be used"
                )

            # 4. Check available quantity.
            if qty > lot.quantity:
                raise ValidationError(
                    f"qty {qty} is above the available "
                    f"{lot.quantity}",
                    details={
                        "available": str(lot.quantity)
                    }
                )

            # 5. Reduce the material quantity.
            lot.quantity -= qty

            # 6. Mark the lot consumed if empty.
            if lot.quantity == Decimal("0.000"):
                lot.status = "consumed"

            # 7. Create the genealogy record.
            link_id = str(uuid4())

            genealogy_link = DBGenealogyLink(
                link_id=link_id,
                link_type="consume",
                parent_lot_id=lot.lot_id,
                po_id=production_order.po_id,
                operation_seq=operation_seq,
                qty=qty,
                created_at=datetime.now(timezone.utc)
            )

            session.add(genealogy_link)

            # 8. Save both changes in one transaction.
            session.commit()

            return jsonify({
                "link_id": link_id
            }), 201

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404


@production_orders_bp.route("/", methods=["POST"])
def create_production_order_api():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "request body must be a JSON object"
        }), 422

    try:
        po_id = clean_text(data.get("po_id"), "po_id")
        item_id = clean_text(data.get("item_id"), "item_id")
        qty_planned = to_quantity(
            data.get("qty_planned"), "qty_planned"
        )

        if qty_planned <= 0:
            raise ValidationError(
                "qty_planned must be greater than zero"
            )

        with SessionLocal() as session:

            existing = session.get(DBProductionOrder, po_id)

            if existing is not None:
                raise ConflictError(
                    "production order already exists"
                )

            production_order = DBProductionOrder(
                po_id=po_id,
                item_id=item_id,
                qty_planned=qty_planned,
                qty_good=Decimal("0.000"),
                started_at=datetime.now(timezone.utc),
                finished_at=None
            )

            session.add(production_order)
            session.commit()

            return jsonify({
                "po_id": po_id,
                "item_id": item_id,
                "qty_planned": str(qty_planned),
                "qty_good": "0.000"
            }), 201

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409
