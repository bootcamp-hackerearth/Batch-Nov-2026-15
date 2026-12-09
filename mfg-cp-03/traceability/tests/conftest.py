from datetime import date

import pytest

from traceability.lots.lot import create_lot
from traceability.production.consume import consume_lot
from traceability.production.orders import create_production_order
from traceability.serials.serial import build_serial, register_serial
from traceability.store import TraceabilityStore


@pytest.fixture
def store():
    return TraceabilityStore()


class Builder:
    """Small helpers so each test reads like the BRD scenario it automates."""

    def __init__(self, store):
        self.s = store
        self._seq = 0

    def lot(self, number, qty=100, item="COMP-1", supplier="SUP-1", unit="kg"):
        return create_lot(self.s, item_id=item, lot_number=number, quantity=qty, unit=unit,
                          supplier_id=supplier, supplier_lot_no=f"S-{number}")

    def po(self, po_id, item="FG01", planned=10):
        return create_production_order(self.s, po_id=po_id, item_id=item, qty_planned=planned)

    def consume(self, po_id, lot, qty, seq=10):
        return consume_lot(self.s, po_id, lot.lot_id, seq, qty)

    def serial(self, po_id, item="FG01"):
        self._seq += 1
        sn = build_serial(item, date(2026, 3, 1), self._seq)
        return register_serial(self.s, sn, item, po_id).serial_no


@pytest.fixture
def b(store):
    return Builder(store)
