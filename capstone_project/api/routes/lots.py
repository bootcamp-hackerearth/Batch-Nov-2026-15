
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, request

from api import db
from api.models.lot import Lot
from api.models.genealogy_link import GenealogyLink

lots_bp = Blueprint("lots", __name__, url_prefix="/api/v1/lots")


@lots_bp.route("", methods=["POST"])
def create_lot():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 422

    required_fields = ["item_id", "lot_number", "quantity", "unit"]

    for field in required_fields:
        if field not in data or data[field] in (None, ""):
            return jsonify({"error": f"{field} is required"}), 422

    try:
        quantity = Decimal(str(data["quantity"]))
    except (InvalidOperation, ValueError):
        return jsonify({"error": "quantity must be a valid number"}), 422

    if not quantity.is_finite() or quantity <= 0:
        return jsonify({"error": "quantity must be greater than zero"}), 422

    item_id = str(data["item_id"]).strip()
    lot_number = str(data["lot_number"]).strip()
    unit = str(data["unit"]).strip()
    supplier_id = data.get("supplier_id")

    if not item_id or not lot_number or not unit:
        return jsonify({"error": "Required fields cannot be blank"}), 422

    if supplier_id is not None:
        supplier_id = str(supplier_id).strip() or None

    existing_lot = Lot.query.filter_by(
        item_id=item_id,
        lot_number=lot_number,
        supplier_id=supplier_id
    ).first()

    if existing_lot:
        return jsonify({
            "error": "A lot with this item, lot number and supplier already exists"
        }), 422

    lot = Lot(
        item_id=item_id,
        lot_number=lot_number,
        quantity=quantity,
        unit=unit,
        supplier_id=supplier_id,
        supplier_lot_no=data.get("supplier_lot_no"),
        status="available",
        received_at=datetime.now(timezone.utc)
    )

    try:
        db.session.add(lot)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({"lot_id": lot.lot_id}), 201


@lots_bp.route("/<string:lot_id>/split", methods=["POST"])
def split_lot(lot_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("parts"), list):
        return jsonify({"error": "parts must be a JSON array"}), 422

    parts = data["parts"]

    if len(parts) < 2:
        return jsonify({"error": "At least two child lots are required"}), 422

    parent = db.session.get(Lot, lot_id)

    if parent is None:
        return jsonify({"error": "Lot not found"}), 404

    if parent.status == "hold":
        return jsonify({"error": "A lot on hold cannot be split"}), 409

    if parent.status == "consumed":
        return jsonify({"error": "A consumed lot cannot be split"}), 409

    quantities = []

    for part in parts:
        if not isinstance(part, dict) or "quantity" not in part:
            return jsonify({"error": "Every part must contain a quantity"}), 422

        try:
            quantity = Decimal(str(part["quantity"]))
        except (InvalidOperation, ValueError):
            return jsonify({"error": "Each quantity must be a valid number"}), 422

        if not quantity.is_finite() or quantity <= 0:
            return jsonify({"error": "Child quantities must be greater than zero"}), 422

        if quantity.as_tuple().exponent < -3:
            return jsonify({"error": "Quantities support at most 3 decimal places"}), 422

        quantities.append(quantity)

    if sum(quantities) != Decimal(str(parent.quantity)):
        return jsonify({
            "error": "The sum of child quantities must equal the parent quantity"
        }), 422

    child_lots = []

    for index, quantity in enumerate(quantities, start=1):
        child_lot_number = f"{parent.lot_number}-S{index}"

        existing_child = Lot.query.filter_by(
            item_id=parent.item_id,
            lot_number=child_lot_number,
            supplier_id=parent.supplier_id
        ).first()

        if existing_child:
            return jsonify({
                "error": f"Child lot number {child_lot_number} already exists"
            }), 422

        child = Lot(
            item_id=parent.item_id,
            lot_number=child_lot_number,
            quantity=quantity,
            unit=parent.unit,
            status="available",
            supplier_id=parent.supplier_id,
            supplier_lot_no=parent.supplier_lot_no,
            received_at=parent.received_at
        )

        child_lots.append(child)

    try:
        for child in child_lots:
            db.session.add(child)

        db.session.flush()

        for child, quantity in zip(child_lots, quantities):
            link = GenealogyLink(
                link_type="split",
                parent_lot_id=parent.lot_id,
                child_lot_id=child.lot_id,
                qty=quantity
            )
            db.session.add(link)

        parent.status = "consumed"

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "child_lot_ids": [child.lot_id for child in child_lots]
    }), 201


@lots_bp.route("/<string:lot_id>/hold", methods=["POST"])
def hold_lot(lot_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 422

    reason = data.get("reason")

    if not isinstance(reason, str) or not reason.strip():
        return jsonify({"error": "reason is required"}), 422

    lot = db.session.get(Lot, lot_id)

    if lot is None:
        return jsonify({"error": "Lot not found"}), 404

    if lot.status == "consumed":
        return jsonify({"error": "A consumed lot cannot be placed on hold"}), 409

    if lot.status != "available":
        return jsonify({"error": "Only available lots can be placed on hold"}), 409

    try:
        lot.status = "hold"
        lot.hold_reason = reason.strip()

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({"status": "hold"}), 200


@lots_bp.route("/<string:lot_id>/release", methods=["POST"])
def release_lot(lot_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 422

    approval_ref = data.get("quality_approval_ref")

    if not isinstance(approval_ref, str) or not approval_ref.strip():
        return jsonify({
            "error": "quality_approval_ref is required"
        }), 422

    lot = db.session.get(Lot, lot_id)

    if lot is None:
        return jsonify({"error": "Lot not found"}), 404

    if lot.status != "hold":
        return jsonify({"error": "Only lots on hold can be released"}), 409

    try:
        lot.status = "released"
        lot.quality_approval_ref = approval_ref.strip()

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({"status": "released"}), 200
