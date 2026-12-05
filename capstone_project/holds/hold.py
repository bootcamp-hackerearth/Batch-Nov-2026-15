from sqlalchemy.orm import Session

from lots.lot import Lot


def place_hold(session: Session, lot_id):
    lot = session.get(Lot, lot_id)

    if lot is None:
        raise LookupError("Lot not found")

    if lot.status not in ("available", "released"):
        raise ValueError("Only available lots can be placed on hold")

    lot.status = "hold"
    session.flush()

    return lot


def release_hold(session: Session, lot_id):
    lot = session.get(Lot, lot_id)

    if lot is None:
        raise LookupError("Lot not found")

    if lot.status != "hold":
        raise ValueError("Lot is not currently on hold")

    lot.status = "released"
    session.flush()

    return lot