
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError

from flask import Blueprint, jsonify, request

from traceability.database.connection import SessionLocal
from traceability.database.models import (
    Shipment as DBShipment,
    ShipmentLine as DBShipmentLine,
    Lot as DBLot,
    Serial as DBSerial,
    GenealogyLink as DBGenealogyLink,
)
from traceability.errors import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from traceability.validation import clean_text, to_quantity


shipments_bp = Blueprint(
    "shipments",
    __name__,
    url_prefix="/api/v1/shipments"
)

ONE = Decimal("1.000")


@shipments_bp.route("/", methods=["POST"], strict_slashes=False)
def create_shipment_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        error = ValidationError("request body must be a JSON object")
        return jsonify(error.to_dict()), 422

    try:
        ship_id = clean_text(data.get("ship_id"), "ship_id")
        customer_id = clean_text(data.get("customer_id"), "customer_id")
        lines = data.get("lines")

        if not isinstance(lines, list) or not lines:
            raise ValidationError(
                "a shipment needs at least one line"
            )

        with SessionLocal() as session:

            if session.get(DBShipment, ship_id) is not None:
                raise ValidationError(
                    f"shipment {ship_id!r} already exists"
                )

            parsed = []
            seen_serials = set()
            lot_totals = defaultdict(lambda: Decimal("0"))

            # STEP 1: Validate every line before changing database records.
            for i, raw in enumerate(lines, start=1):

                if not isinstance(raw, dict):
                    raise ValidationError(
                        f"line {i} must be an object"
                    )

                serial_no = clean_text(
                    raw.get("serial_no"),
                    f"lines[{i}].serial_no",
                    required=False,
                )

                lot_id = clean_text(
                    raw.get("lot_id"),
                    f"lines[{i}].lot_id",
                    required=False,
                )

                if (serial_no is None) == (lot_id is None):
                    raise ValidationError(
                        f"line {i} needs exactly one of "
                        "serial_no or lot_id"
                    )

                # Finished serial shipment
                if serial_no is not None:

                    serial = session.get(DBSerial, serial_no)

                    if serial is None:
                        raise NotFoundError("serial not found")

                    if serial_no in seen_serials:
                        raise ValidationError(
                            f"serial {serial_no!r} appears twice "
                            "in the shipment"
                        )

                    seen_serials.add(serial_no)

                    if raw.get("qty") is not None:
                        qty = to_quantity(
                            raw["qty"],
                            f"lines[{i}].qty"
                        )
                        if qty != ONE:
                            raise ValidationError(
                                f"line {i}: a serial is shipped "
                                "with qty 1"
                            )

                    if serial.status == "shipped":
                        raise ConflictError(
                            f"serial {serial_no!r} was already shipped"
                        )

                    if serial.status == "scrapped":
                        raise ConflictError(
                            f"serial {serial_no!r} is scrapped"
                        )

                    consume_link = (
                        session.query(DBGenealogyLink)
                        .filter(
                            DBGenealogyLink.link_type == "consume",
                            DBGenealogyLink.po_id == serial.po_id,
                        )
                        .first()
                    )

                    if consume_link is None:
                        raise ValidationError(
                            f"serial {serial_no!r} cannot ship: "
                            f"order {serial.po_id!r} has no "
                            "recorded lot consumption"
                        )

                    parsed.append({
                        "type": "serial",
                        "serial": serial,
                        "qty": ONE,
                    })

                # Lot shipment
                else:

                    lot = (
                        session.query(DBLot)
                        .filter(DBLot.lot_id == lot_id)
                        .with_for_update()
                        .first()
                    )

                    if lot is None:
                        raise NotFoundError("lot not found")

                    if lot.status == "hold":
                        raise ConflictError(
                            f"lot {lot.lot_number!r} is on hold",
                            details={"lot_id": lot.lot_id},
                        )

                    qty = to_quantity(
                        raw.get("qty"),
                        f"lines[{i}].qty"
                    )

                    lot_totals[lot_id] += qty

                    if lot_totals[lot_id] > lot.quantity:
                        raise ValidationError(
                            f"shipping {lot_totals[lot_id]} of lot "
                            f"{lot.lot_number!r} exceeds the "
                            f"available {lot.quantity}"
                        )

                    parsed.append({
                        "type": "lot",
                        "lot": lot,
                        "qty": qty,
                    })

            # STEP 2: All lines are valid. Now apply the changes.
            now = datetime.now(timezone.utc)

            shipment = DBShipment(
                ship_id=ship_id,
                customer_id=customer_id,
                ship_date=now.date(),
            )

            session.add(shipment)
            session.flush()

            for line in parsed:

                if line["type"] == "serial":
                    serial = line["serial"]
                    serial.status = "shipped"

                    serial_no = serial.serial_no
                    lot_id = None
                    qty = ONE
                    po_id = serial.po_id

                    genealogy_link = DBGenealogyLink(
                        link_id=str(uuid4()),
                        link_type="ship",
                        po_id=po_id,
                        serial_no=serial_no,
                        qty=qty,
                        created_at=now,
                    )

                else:
                    lot = line["lot"]
                    qty = line["qty"]

                    lot.quantity -= qty

                    if lot.quantity == Decimal("0.000"):
                        lot.status = "consumed"

                    serial_no = None
                    lot_id = lot.lot_id

                    genealogy_link = DBGenealogyLink(
                        link_id=str(uuid4()),
                        link_type="ship",
                        parent_lot_id=lot_id,
                        qty=qty,
                        created_at=now,
                    )

                shipment_line = DBShipmentLine(
                    shipment_line_id=str(uuid4()),
                    ship_id=ship_id,
                    serial_no=serial_no,
                    lot_id=lot_id,
                    qty=qty,
                )

                session.add(shipment_line)
                session.add(genealogy_link)

            # Commit all shipment changes together.
            session.commit()

            return jsonify({"ship_id": ship_id}), 201

    except ValidationError as error:
        return jsonify(error.to_dict()), 422

    except ConflictError as error:
        return jsonify(error.to_dict()), 409

    except NotFoundError as error:
        return jsonify(error.to_dict()), 404
    
    except SQLAlchemyError:
        session.rollback()
        return jsonify({
            "error": "DatabaseError",
            "message": "shipment could not be created",
            "status": 500,
            "details": {},
        }), 500