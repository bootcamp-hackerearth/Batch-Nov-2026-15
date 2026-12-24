"""Hold and release management for material lots (F-08, R-02)."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from traceability.ids import new_uuid, normalize_uuid
from traceability.lots.lot import Lot


@dataclass
class HoldRecord:
    """Audit record capturing a hold or release event without mutating genealogy."""

    lot_id: str
    action: str
    reason_or_ref: str
    recorded_at: datetime
    hold_id: str = field(default_factory=new_uuid)

    def __post_init__(self) -> None:
        self.lot_id = normalize_uuid(self.lot_id, "lot_id")
        self.hold_id = normalize_uuid(self.hold_id, "hold_id")


def place_lot_on_hold(
    lot: Lot,
    reason: str,
    recorded_at: Optional[datetime] = None,
) -> HoldRecord:
    """Place an available or released lot on hold (F-08)."""
    if not reason or not reason.strip():
        raise ValueError("Hold reason cannot be empty")

    current_status = lot.status.lower()
    if current_status == "consumed":
        raise ValueError(f"Lot {lot.lot_id} is already consumed and cannot be placed on hold")

    if current_status == "hold":
        raise ValueError(f"Lot {lot.lot_id} is already on hold")

    lot.status = "hold"
    return HoldRecord(
        lot_id=lot.lot_id,
        action="HOLD",
        reason_or_ref=reason.strip(),
        recorded_at=recorded_at or datetime.now(),
    )


def release_lot_from_hold(
    lot: Lot,
    quality_approval_ref: str,
    recorded_at: Optional[datetime] = None,
) -> HoldRecord:
    """Release a held lot with a mandatory quality approval reference (F-08)."""
    if not quality_approval_ref or not quality_approval_ref.strip():
        raise ValueError("Quality approval reference is required to release a lot from hold")

    if lot.status.lower() != "hold":
        raise ValueError(f"Lot {lot.lot_id} is not currently on hold")

    lot.status = "released"
    return HoldRecord(
        lot_id=lot.lot_id,
        action="RELEASE",
        reason_or_ref=quality_approval_ref.strip(),
        recorded_at=recorded_at or datetime.now(),
    )


def ensure_lot_not_on_hold(lot: Lot, operation: str = "processed") -> None:
    """Enforce R-02: held lots can never be consumed, split, or shipped."""
    if lot.status.lower() == "hold":
        raise ValueError(f"Lot {lot.lot_id} is on hold and cannot be {operation}")