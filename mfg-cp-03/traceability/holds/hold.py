"""F-08 Hold and release; R-02 central guard."""
from __future__ import annotations

from ..errors import ConflictError, ValidationError
from ..models import HoldEvent, Lot, LotStatus
from ..validation import clean_text


def ensure_not_on_hold(lot: Lot, action: str) -> None:
    """R-02: a lot on hold is never consumed, shipped, split or merged."""
    if lot.status is LotStatus.HOLD:
        raise ConflictError(f"lot {lot.lot_number!r} is on hold and cannot be {action}",
                            details={"lot_id": lot.lot_id})


def place_hold(store, lot_id: str, reason: str | None = None) -> Lot:
    lot = store.get_lot(lot_id)
    if lot.status is LotStatus.CONSUMED:
        raise ConflictError(f"lot {lot.lot_number!r} is consumed and cannot be put on hold")
    note = clean_text(reason, "reason", required=False) or ""
    if lot.status is not LotStatus.HOLD:              # idempotent if already on hold
        lot.status = LotStatus.HOLD
        store.hold_log.append(HoldEvent(lot.lot_id, "hold", note, store.now()))
    return lot


def release_hold(store, lot_id: str, quality_approval_ref: str | None) -> Lot:
    lot = store.get_lot(lot_id)
    ref = clean_text(quality_approval_ref, "quality_approval_ref")   # 422 if missing
    if lot.status is not LotStatus.HOLD:
        raise ConflictError(f"lot {lot.lot_number!r} is not on hold")
    lot.status = LotStatus.RELEASED
    store.hold_log.append(HoldEvent(lot.lot_id, "release", ref, store.now()))
    return lot
