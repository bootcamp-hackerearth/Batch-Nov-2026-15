"""Shipment model and dispatch operations for customer dispatch records (F-05)."""

from dataclasses import dataclass, field
from datetime import datetime
from math import isclose
from typing import Optional

from traceability.ids import is_non_empty_text, new_uuid, normalize_uuid
from traceability.lots.lot import Lot
from traceability.serials.serial import Serial
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.genealogy_link import GenealogyLink


@dataclass
class Shipment:
    """Represent a shipment dispatched to a customer."""

    ship_id: str
    customer_id: str
    ship_date: datetime
    lines: list[ShipmentLine] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not is_non_empty_text(self.ship_id, 64):
            raise ValueError("Shipment ID must be a non-empty string (max 64 chars)")
        self.ship_id = self.ship_id.strip()

        if not is_non_empty_text(self.customer_id, 64):
            raise ValueError("Customer ID must be a non-empty string (max 64 chars)")
        self.customer_id = self.customer_id.strip()

        if not isinstance(self.ship_date, datetime):
            raise TypeError("ship_date must be a datetime object")

    def add_line(self, line: ShipmentLine) -> None:
        """Attach a validated shipment line to this shipment."""
        if line.ship_id != self.ship_id:
            raise ValueError("Shipment line ship_id must match parent shipment ship_id")
        self.lines.append(line)

    def dispatch(
        self,
        lots_by_id: dict[str, Lot],
        serials_by_no: dict[str, Serial],
        genealogy_links: list[GenealogyLink],
        link_ids: Optional[list[str]] = None,
    ) -> list[GenealogyLink]:
        """Validate all lines and aggregate lot quantities, update statuses, and create SHIP links."""
        if not self.lines:
            raise ValueError("Shipment must contain at least one line")

        if link_ids is None:
            resolved_ids = [new_uuid() for _ in self.lines]
        else:
            if len(link_ids) != len(self.lines):
                raise ValueError(f"Expected {len(self.lines)} link_ids, got {len(link_ids)}")
            resolved_ids = [normalize_uuid(lid, "link_id") for lid in link_ids]

        for line in self.lines:
            line.validate_dispatch(lots_by_id, serials_by_no, genealogy_links)

        requested_by_lot: dict[str, float] = {}
        for line in self.lines:
            if not (line.serial_no and line.serial_no in serials_by_no):
                if line.lot_id is not None and line.lot_id in lots_by_id:
                    requested_by_lot[line.lot_id] = (
                        requested_by_lot.get(line.lot_id, 0.0) + line.qty
                    )

        for lot_id, total_qty in requested_by_lot.items():
            available = lots_by_id[lot_id].quantity
            if total_qty > available and not isclose(total_qty, available, rel_tol=0, abs_tol=1e-9):
                raise ValueError(
                    f"Aggregate shipment quantity ({total_qty}) for lot {lot_id} "
                    f"exceeds available quantity ({available}) (R-01)"
                )

        created_links: list[GenealogyLink] = []
        for link_id, line in zip(resolved_ids, self.lines):
            if line.serial_no and line.serial_no in serials_by_no:
                serials_by_no[line.serial_no].status = "shipped"
            elif line.lot_id is not None and line.lot_id in lots_by_id:
                lot = lots_by_id[line.lot_id]
                lot.quantity -= line.qty
                if isclose(lot.quantity, 0.0, rel_tol=0, abs_tol=1e-9):
                    lot.quantity = 0.0
                    lot.status = "consumed"

            created_links.append(line.to_genealogy_link(link_id=link_id, created_at=self.ship_date))

        return created_links