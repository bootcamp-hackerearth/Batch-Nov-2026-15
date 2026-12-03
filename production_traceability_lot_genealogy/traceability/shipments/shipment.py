"""Shipment model and dispatch operations for customer dispatch records (F-05)."""

from dataclasses import dataclass, field
from datetime import datetime

from traceability.lots.lot import Lot
from traceability.serials.serial import Serial
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.genealogy_link import GenealogyLink


@dataclass
class Shipment:
    """Represent a shipment dispatched to a customer."""

    ship_id: int
    customer_id: int
    ship_date: datetime
    lines: list[ShipmentLine] = field(default_factory=list)

    def __post_init__(self):
        """Validate shipment details after object creation."""
        if self.ship_id <= 0:
            raise ValueError("Shipment ID must be positive")

        if self.customer_id <= 0:
            raise ValueError("Customer ID must be positive")

        if not isinstance(self.ship_date, datetime):
            raise TypeError("ship_date must be a datetime object")

    def add_line(self, line: ShipmentLine) -> None:
        """Attach a validated shipment line to this shipment."""
        if line.ship_id != self.ship_id:
            raise ValueError("Shipment line ship_id must match parent shipment ship_id")
        self.lines.append(line)

    def dispatch(
        self,
        lots_by_id: dict[int, Lot],
        serials_by_no: dict[str, Serial],
        genealogy_links: list[GenealogyLink],
        first_link_id: int,
    ) -> list[GenealogyLink]:
        """Validate all lines, update serial/lot statuses, and create SHIP genealogy links."""
        if not self.lines:
            raise ValueError("Shipment must contain at least one line")

        if first_link_id <= 0:
            raise ValueError("First link ID must be positive")

        # Validate all lines first so dispatch is atomic
        for line in self.lines:
            line.validate_dispatch(lots_by_id, serials_by_no, genealogy_links)

        created_links: list[GenealogyLink] = []
        for index, line in enumerate(self.lines):
            if line.serial_no and line.serial_no in serials_by_no:
                serials_by_no[line.serial_no].status = "shipped"
            elif line.lot_id is not None and line.lot_id in lots_by_id:
                lot = lots_by_id[line.lot_id]
                lot.quantity -= line.qty
                if lot.quantity == 0:
                    lot.status = "consumed"

            link = line.to_genealogy_link(
                link_id=first_link_id + index,
                created_at=self.ship_date,
            )
            created_links.append(link)

        return created_links