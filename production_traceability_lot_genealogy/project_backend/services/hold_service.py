
from datetime import datetime, timezone

from extensions import db
from models.lot import Lot
from models.lot_hold import LotHold


def place_lot_on_hold(lot_id, hold_reason, inspection_reference):
    if not isinstance(hold_reason, str) or not hold_reason.strip():
        raise ValueError("Hold reason is required")

    if not isinstance(inspection_reference, str) or not inspection_reference.strip():
        raise ValueError("Inspection reference is required")

    try:
        lot = Lot.query.filter_by(
            lot_id=lot_id
        ).with_for_update().first()

        if lot is None:
            raise ValueError("Lot not found")

        if lot.status == "hold":
            raise ValueError("Lot is already on hold")

        if lot.status == "consumed":
            raise ValueError("Consumed lot cannot be placed on hold")

        hold = LotHold(
            lot_id=lot.lot_id,
            hold_reason=hold_reason.strip(),
            inspection_reference=inspection_reference.strip()
        )

        lot.status = "hold"

        db.session.add(hold)
        db.session.commit()

        return hold

    except Exception:
        db.session.rollback()
        raise


def release_lot_hold(hold_id, quality_approval_reference, release_reason):
    if (
        not isinstance(quality_approval_reference, str)
        or not quality_approval_reference.strip()
    ):
        raise ValueError("Quality approval reference is required")

    if not isinstance(release_reason, str) or not release_reason.strip():
        raise ValueError("Release reason is required")

    try:
        hold = LotHold.query.filter_by(
            hold_id=hold_id
        ).with_for_update().first()

        if hold is None:
            raise ValueError("Hold record not found")

        if hold.released_at is not None:
            raise ValueError("This hold has already been released")

        lot = Lot.query.filter_by(
            lot_id=hold.lot_id
        ).with_for_update().first()

        if lot is None:
            raise ValueError("Associated lot not found")

        if lot.status != "hold":
            raise ValueError("Lot is not currently on hold")

        hold.released_at = datetime.now(timezone.utc).replace(tzinfo=None)
        hold.quality_approval_reference = (
            quality_approval_reference.strip()
        )
        hold.release_reason = release_reason.strip()

        lot.status = "released"

        db.session.commit()
        return hold

    except Exception:
        db.session.rollback()
        raise


def get_lot_hold_history(lot_id):
    lot = Lot.query.filter_by(lot_id=lot_id).first()

    if lot is None:
        raise ValueError("Lot not found")

    return LotHold.query.filter_by(
        lot_id=lot_id
    ).order_by(LotHold.held_at.desc()).all()


def get_hold_by_id(hold_id):
    hold = LotHold.query.filter_by(hold_id=hold_id).first()

    if hold is None:
        raise ValueError("Hold record not found")

    return hold
