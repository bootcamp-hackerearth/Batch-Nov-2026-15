# F-03 [Feature 03: Production Order Lifecycle & Factory Job Tickets]
from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any

try:
    from traceability.errors import NotFoundError, ValidationError
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from errors import NotFoundError, ValidationError

VALID_ORDER_STATUSES = {"planned", "in_progress", "completed"}


def _utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ProductionOrder:
    """Represents a factory production order converting raw lots into finished goods."""

    def __init__(
        self,
        po_id: str,
        item_id: str,
        qty_planned: float,
        qty_good: float = 0.0,
        status: str = "planned",
        started_at: str | None = None,
        finished_at: str | None = None,
    ) -> None:
        if not po_id or not po_id.strip():
            raise ValidationError("Rejected (422): Production order ID is required")
        if not item_id or not item_id.strip():
            raise ValidationError("Rejected (422): Item ID is required")
        if qty_planned <= 0:
            raise ValidationError("Rejected (422): Planned quantity must be greater than 0")
        if qty_good < 0 or qty_good > qty_planned:
            raise ValidationError("Rejected (422): Good quantity must be between 0 and planned quantity")
        if status not in VALID_ORDER_STATUSES:
            raise ValidationError(f"Rejected (422): Invalid order status '{status}'")

        self.po_id: str = po_id.strip()
        self.item_id: str = item_id.strip()
        self.qty_planned: float = float(qty_planned)
        self.qty_good: float = float(qty_good)
        self.status: str = status
        self.started_at: str | None = started_at
        self.finished_at: str | None = finished_at

    def start(self, started_at: str | None = None) -> None:
        """Move a planned order into active production."""
        if self.status != "planned":
            raise ValidationError(f"Rejected (422): Cannot start order in '{self.status}' state")
        self.status = "in_progress"
        self.started_at = started_at or _utc_now_iso()

    def complete(self, qty_good: float, finished_at: str | None = None) -> None:
        """Record produced good units and close an in-progress production order."""
        if self.status != "in_progress":
            raise ValidationError(
                f"Rejected (422): Cannot complete order {self.po_id} from '{self.status}' state; start it first"
            )
        if qty_good < 0 or qty_good > self.qty_planned:
            raise ValidationError("Rejected (422): Good quantity must be between 0 and planned quantity")

        self.qty_good = float(qty_good)
        self.status = "completed"
        self.finished_at = finished_at or _utc_now_iso()

    def to_dict(self) -> dict[str, Any]:
        """Serialize order fields for JSON persistence."""
        return {
            "po_id": self.po_id,
            "item_id": self.item_id,
            "qty_planned": self.qty_planned,
            "qty_good": self.qty_good,
            "status": self.status,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProductionOrder":
        """Reconstruct a ProductionOrder instance from a stored dictionary."""
        return cls(
            po_id=data["po_id"],
            item_id=data["item_id"],
            qty_planned=data["qty_planned"],
            qty_good=data.get("qty_good", 0.0),
            status=data.get("status", "planned"),
            started_at=data.get("started_at"),
            finished_at=data.get("finished_at"),
        )

    def __str__(self) -> str:
        return (
            f"[PO] {self.po_id} | Item: {self.item_id} | "
            f"Planned: {self.qty_planned} | Good: {self.qty_good} | Status: {self.status}"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ProductionOrder):
            return NotImplemented
        return self.po_id == other.po_id


def create_production_order(
    orders_by_id: dict[str, dict[str, Any]],
    po_id: str,
    item_id: str,
    qty_planned: float,
) -> dict[str, Any]:
    """Create and store a new production order dictionary keyed by po_id."""
    if po_id in orders_by_id:
        raise ValidationError(f"Rejected (422): Duplicate production order {po_id}")

    order = ProductionOrder(po_id=po_id, item_id=item_id, qty_planned=qty_planned)
    record = order.to_dict()
    orders_by_id[order.po_id] = record
    return record


def start_production_order(
    orders_by_id: dict[str, dict[str, Any]],
    po_id: str,
) -> dict[str, Any]:
    """Transition a planned production order into in_progress."""
    existing = orders_by_id.get(po_id)
    if existing is None:
        raise NotFoundError(f"Rejected (404): Production order {po_id} not found")

    order = ProductionOrder.from_dict(existing)
    order.start()
    updated = order.to_dict()
    orders_by_id[po_id] = updated
    return updated


def complete_production_order(
    orders_by_id: dict[str, dict[str, Any]],
    po_id: str,
    qty_good: float,
) -> dict[str, Any]:
    """Mark an in-progress production order completed with verified good quantity."""
    existing = orders_by_id.get(po_id)
    if existing is None:
        raise NotFoundError(f"Rejected (404): Production order {po_id} not found")

    order = ProductionOrder.from_dict(existing)
    order.complete(qty_good=qty_good)
    updated = order.to_dict()
    orders_by_id[po_id] = updated
    return updated


if __name__ == "__main__":
    orders: dict[str, dict[str, Any]] = {}
    po_record = create_production_order(orders, "PO-2026-01", "GEAR-X", 50.0)
    print("Created:", po_record)

    started = start_production_order(orders, "PO-2026-01")
    print("Started:", started)

    completed = complete_production_order(orders, "PO-2026-01", 48.0)
    print("Completed:", ProductionOrder.from_dict(completed))