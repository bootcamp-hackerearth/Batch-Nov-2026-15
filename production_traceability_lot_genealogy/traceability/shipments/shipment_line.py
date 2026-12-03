
"""Shipment line model for tracking dispatched items."""

from dataclasses import dataclass


@dataclass
class ShipmentLine:
    """Represent an item or lot included in a shipment."""

    ship_id: int
    serial_no: str
    lot_id: int
    qty: float
