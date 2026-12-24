"""Genealogy link model and append-only ledger for manufacturing traceability (R-04)."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from traceability.ids import is_non_empty_text, new_uuid, normalize_uuid


class ImmutableGenealogyError(Exception):
    """Raised when attempting to modify or delete append-only genealogy records (R-04)."""


@dataclass(frozen=True)
class GenealogyLink:
    """Represent an immutable relationship between manufacturing entities."""

    link_id: str
    link_type: str
    parent_lot_id: Optional[str]
    child_lot_id: Optional[str]
    po_id: Optional[str]
    operation_seq: Optional[int]
    serial_no: Optional[str]
    qty: float
    created_at: datetime
    reason: Optional[str] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "link_id", normalize_uuid(self.link_id, "link_id"))

        if self.parent_lot_id is not None:
            object.__setattr__(self, "parent_lot_id", normalize_uuid(self.parent_lot_id, "parent_lot_id"))

        if self.child_lot_id is not None:
            object.__setattr__(self, "child_lot_id", normalize_uuid(self.child_lot_id, "child_lot_id"))

        if self.po_id is not None:
            if not is_non_empty_text(self.po_id, 64):
                raise ValueError("Production order ID must be null or a non-empty string (max 64 chars)")
            object.__setattr__(self, "po_id", self.po_id.strip())

        if self.operation_seq is not None:
            if isinstance(self.operation_seq, bool) or not isinstance(self.operation_seq, int):
                raise ValueError("operation_seq must be an integer or None")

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
        reason: str,
        created_at: datetime,
        link_id: Optional[str] = None,
        parent_lot_id: Optional[str] = None,
        child_lot_id: Optional[str] = None,
        po_id: Optional[str] = None,
        operation_seq: Optional[int] = None,
        serial_no: Optional[str] = None,
        qty: float = 0.0,
    ) -> GenealogyLink:
        """Append a CORRECTION link with a mandatory reason without altering past records."""
        resolved_link_id = normalize_uuid(link_id, "link_id") if link_id is not None else new_uuid()
        correction = GenealogyLink(
            link_id=resolved_link_id,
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

    def update(self, link_id: str, **changes: object) -> None:
        """Disallow in-place updates on append-only genealogy records (R-04)."""
        raise ImmutableGenealogyError(
            f"Genealogy link {link_id} is append-only and cannot be edited (R-04)"
        )

    def delete(self, link_id: str) -> None:
        """Disallow deleting append-only genealogy records (R-04)."""
        raise ImmutableGenealogyError(
            f"Genealogy link {link_id} is append-only and cannot be deleted (R-04)"
        )

    def __len__(self) -> int:
        return len(self._links)

    def __iter__(self) -> Iterator[GenealogyLink]:
        return iter(self._links)