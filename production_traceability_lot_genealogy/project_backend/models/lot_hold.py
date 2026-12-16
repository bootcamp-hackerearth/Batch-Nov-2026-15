
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db


class LotHold(db.Model):
    __tablename__ = "lot_hold"

    hold_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    lot_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("lot.lot_id"),
        nullable=False
    )

    hold_reason: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    inspection_reference: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    held_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    released_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True
    )

    quality_approval_reference: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )

    release_reason: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )
