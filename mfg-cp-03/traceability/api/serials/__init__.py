
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from traceability.database.connection import SessionLocal
from traceability.database.models import (
    ProductionOrder as DBProductionOrder,
    Serial as DBSerial,
    GenealogyLink as DBGenealogyLink,
)
from traceability.errors import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from traceability.validation import clean_text
from traceability.serials.serial import validate_serial


serials_bp = Blueprint(
    "serials",
    __name__,
    url_prefix="/api/v1/serials"
)


@serials_bp.route("/", methods=["POST"], strict_slashes=False)
def register_serial_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        serial_no = clean_text(data.get("serial_no"), "serial_no")
        item_id = clean_text(data.get("item_id"), "item_id")
        po_id = clean_text(data.get("po_id"), "po_id")

        # R-08: Validate serial format and check digit.
        validate_serial(serial_no)

        with SessionLocal() as session:
            production_order = session.get(DBProductionOrder, po_id)

            if production_order is None:
                raise NotFoundError("production order not found")

            if production_order.item_id != item_id:
                raise ValidationError(
                    "item_id does not match the production order"
                )

            if session.get(DBSerial, serial_no) is not None:
                raise ConflictError("serial number already registered")

            now = datetime.now(timezone.utc)

            serial = DBSerial(
                serial_no=serial_no,
                item_id=item_id,
                po_id=po_id,
                produced_at=now,
                status="produced",
            )

            genealogy_link = DBGenealogyLink(
                link_id=str(uuid4()),
                link_type="pack",
                po_id=po_id,
                serial_no=serial_no,
                qty=Decimal("1.000"),
                created_at=now,
            )

            session.add(serial)

            # Insert serial first so the genealogy foreign key is valid.
            session.flush()


            # Update the production order's good quantity.
            production_order.qty_good += Decimal("1.000")

            session.add(genealogy_link)
            session.commit()

            return jsonify({"serial_no": serial_no}), 201

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404

    except IntegrityError:
        return jsonify({
            "error": "ConflictError",
            "message": "serial number already registered",
            "status": 409,
            "details": {},
        }), 409
    
@serials_bp.route("/", methods=["GET"], strict_slashes=False)
def get_serials_api():

    try:
        with SessionLocal() as session:

            serials = (
                session.query(DBSerial)
                .order_by(DBSerial.produced_at.desc())
                .all()
            )

            result = []

            for serial in serials:
                result.append({
                    "serial_no": serial.serial_no,
                    "item_id": serial.item_id,
                    "po_id": serial.po_id,
                    "produced_at": serial.produced_at.isoformat(),
                    "status": serial.status
                })

            return jsonify(result), 200

    except Exception:
        return jsonify({
            "error": "Internal Server Error",
            "message": "Unable to retrieve serial records."
        }), 500