"""Shipment model for customer dispatch records."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Shipment:
    """Represent a shipment dispatched to a customer."""

    ship_id: int
    customer_id: int
    ship_date: datetime
