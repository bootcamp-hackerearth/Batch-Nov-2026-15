"""Genealogy link model and append-only ledger for manufacturing traceability (R-04)."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


class ImmutableGenealogyError(Exception):
    """Raised when attempting to modify or delete append-only genealogy records (R-04)."""


@dataclass(frozen=True)
class GenealogyLink:
    """Represent an immutable relationship between manufacturing entities."""

    link_id: int
    link_type: str
    parent_lot_id: Optional[int]
    child_lot_id: Optional[int]
    po_id: Optional[int]
    operation_seq: int
    serial_no: Optional[str]
    qty: float
    created_at: datetime
    reason: Optional[str] = None

    def __post_init__(self) -> None:
        if self.link_id <= 0:
            raise ValueError("Link ID must be positive")

        if not self.link_type or not self.link_type.strip():
            raise ValueError("Link type cannot be empty")

        if not isinstance(self.created_at, datetime):
            raise TypeError("created_at must be a datetime object")

        if self.link_type.strip().upper() == "CORRECTION":
            if not self.reason or not self.reason.strip():
                raise ValueError("Correction genealogy links require a non-empty reason (R-04)")


class GenealogyLedger:
    """Append-only store for GenealogyLink records enforcing R-04."""

    def __init__(self, initial_links: Optional[list[GenealogyLink]] = None) -> None:
        self._links: list[GenealogyLink] = []
        if initial_links:
            for link in initial_links:
                self.append(link)

    def append(self, link: GenealogyLink) -> GenealogyLink:
        """Append a new genealogy link; duplicate link IDs cannot overwrite existing rows."""
        if any(existing.link_id == link.link_id for existing in self._links):
            raise ImmutableGenealogyError(
                f"Cannot overwrite existing genealogy link_id={link.link_id} (R-04)"
            )
        self._links.append(link)
        return link

    def record_correction(
        self,
        link_id: int,
        reason: str,
        created_at: datetime,
        parent_lot_id: Optional[int] = None,
        child_lot_id: Optional[int] = None,
        po_id: Optional[int] = None,
        operation_seq: int = 0,
        serial_no: Optional[str] = None,
        qty: float = 0.0,
    ) -> GenealogyLink:
        """Append a CORRECTION link with a mandatory reason without altering past records."""
        correction = GenealogyLink(
            link_id=link_id,
            link_type="CORRECTION",
            parent_lot_id=parent_lot_id,
            child_lot_id=child_lot_id,
            po_id=po_id,
            operation_seq=operation_seq,
            serial_no=serial_no,
            qty=qty,
            created_at=created_at,
            reason=reason,
        )
        return self.append(correction)

    def update(self, link_id: int, **changes: object) -> None:
        """Disallow in-place updates on append-only genealogy records (R-04)."""
        raise ImmutableGenealogyError(
            f"Genealogy link {link_id} is append-only and cannot be edited (R-04)"
        )

    def delete(self, link_id: int) -> None:
        """Disallow deleting append-only genealogy records (R-04)."""
        raise ImmutableGenealogyError(
            f"Genealogy link {link_id} is append-only and cannot be deleted (R-04)"
        )

    def __len__(self) -> int:
        return len(self._links)

    def __iter__(self) -> Iterator[GenealogyLink]:
        return iter(self._links)