"""In-memory repository for Sprint 1. Sprint 2 replaces it with SQLAlchemy/MySQL models."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Callable, Optional

from .errors import NotFoundError, ValidationError
from .genealogy import GenealogyLog, ShipmentIndex
from .models import (GenealogyLink, HoldEvent, Lot, ProductionOrder, Serial, Shipment,
                     ShipmentLine, utcnow)


class TraceabilityStore:
    def __init__(self, clock: Optional[Callable[[], datetime]] = None) -> None:
        self._clock = clock or utcnow
        self.lots: dict[str, Lot] = {}
        self._lot_keys: dict[tuple, str] = {}              # (item, supplier, lot_number) -> id
        self._lots_by_number: dict[str, list[str]] = {}
        self.production_orders: dict[str, ProductionOrder] = {}
        self.serials: dict[str, Serial] = {}
        self.genealogy = GenealogyLog()
        self.shipment_index = ShipmentIndex()
        self.hold_log: list[HoldEvent] = []

    # -- helpers -----------------------------------------------------------------------
    def now(self) -> datetime:
        return self._clock()

    @staticmethod
    def new_id() -> str:
        return str(uuid.uuid4())

    @property
    def shipments(self) -> dict[str, Shipment]:
        return self.shipment_index.shipments

    # -- lots --------------------------------------------------------------------------
    def lot_key_exists(self, item_id: str, supplier_id: Optional[str], lot_number: str) -> bool:
        return (item_id, supplier_id, lot_number) in self._lot_keys

    def add_lot(self, lot: Lot) -> Lot:
        key = (lot.item_id, lot.supplier_id, lot.lot_number)
        if key in self._lot_keys:
            raise ValidationError(
                f"lot_number {lot.lot_number!r} already exists for item {lot.item_id!r} "
                f"and supplier {lot.supplier_id!r}")
        self.lots[lot.lot_id] = lot
        self._lot_keys[key] = lot.lot_id
        self._lots_by_number.setdefault(lot.lot_number, []).append(lot.lot_id)
        return lot

    def get_lot(self, lot_id: str) -> Lot:
        try:
            return self.lots[lot_id]
        except KeyError:
            raise NotFoundError(f"lot {lot_id} not found") from None

    def lots_by_number(self, lot_number: str) -> list[Lot]:
        return [self.lots[i] for i in self._lots_by_number.get(lot_number, [])]

    # -- other records -----------------------------------------------------------------
    def add_production_order(self, po: ProductionOrder) -> ProductionOrder:
        if po.po_id in self.production_orders:
            raise ValidationError(f"production order {po.po_id!r} already exists")
        self.production_orders[po.po_id] = po
        return po

    def get_production_order(self, po_id: str) -> ProductionOrder:
        try:
            return self.production_orders[po_id]
        except KeyError:
            raise NotFoundError(f"production order {po_id!r} not found") from None

    def add_serial(self, serial: Serial) -> Serial:
        if serial.serial_no in self.serials:
            raise ValidationError(f"serial {serial.serial_no!r} already exists")
        self.serials[serial.serial_no] = serial
        return serial

    def get_serial(self, serial_no: str) -> Serial:
        try:
            return self.serials[serial_no]
        except KeyError:
            raise NotFoundError(f"serial {serial_no!r} not found") from None

    def add_shipment(self, shipment: Shipment, lines: list[ShipmentLine]) -> None:
        if shipment.ship_id in self.shipments:
            raise ValidationError(f"shipment {shipment.ship_id!r} already exists")
        self.shipment_index.add(shipment, lines)
