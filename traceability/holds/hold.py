
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class HoldStatus(Enum):
    ACTIVE = "hold"
    RELEASED = "released"


@dataclass
class HoldRecord:
    lot_id: UUID
    reason: str

    hold_id: UUID = field(default_factory=uuid4)

    status: HoldStatus = HoldStatus.ACTIVE

    placed_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    quality_approval_ref: str | None = None
    released_at: datetime | None = None

    def __post_init__(self):
        if not self.reason.strip():
            raise ValueError("Hold reason cannot be empty")

    def release(self, quality_approval_ref: str):
        if self.status == HoldStatus.RELEASED:
            raise ValueError("Lot is already released")

        if not quality_approval_ref.strip():
            raise ValueError(
                "Quality approval reference is required"
            )

        self.quality_approval_ref = quality_approval_ref
        self.released_at = datetime.now(timezone.utc)
        self.status = HoldStatus.RELEASED
