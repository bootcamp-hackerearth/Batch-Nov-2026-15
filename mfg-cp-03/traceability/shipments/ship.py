"""F-05 Shipment (R-02). Validates every line first, then applies all changes together."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import Any, Mapping, Optional, Sequence

from ..errors import ConflictError, ValidationError
from ..holds.hold import ensure_not_on_hold
from ..lots.lot import mark_depleted_if_empty
from ..models import (GenealogyLink, LinkType, SerialStatus, Shipment, ShipmentLine)
from ..validation import clean_text, to_quantity

ONE = Decimal("1.000")


def create_shipment(store, ship_id, customer_id, lines: Sequence[Mapping[str, Any]],
                    ship_date: Optional[date] = None) -> Shipment:
    ship_id = clean_text(ship_id, "ship_id")
    customer_id = clean_text(customer_id, "customer_id")
    if ship_id in store.shipments:
        raise ValidationError(f"shipment {ship_id!r} already exists")
    if not isinstance(lines, (list, tuple)) or not lines:
        raise ValidationError("a shipment needs at least one line")
    if ship_date is not None and not isinstance(ship_date, date):
        raise ValidationError("ship_date must be a date")

    parsed: list[ShipmentLine] = []
    seen_serials: set[str] = set()
    lot_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for i, raw in enumerate(lines, start=1):
        if not isinstance(raw, Mapping):
            raise ValidationError(f"line {i} must be an object")
        serial_no = clean_text(raw.get("serial_no"), f"lines[{i}].serial_no", required=False)
        lot_id = clean_text(raw.get("lot_id"), f"lines[{i}].lot_id", required=False)
        if (serial_no is None) == (lot_id is None):
            raise ValidationError(f"line {i} needs exactly one of serial_no or lot_id")

        if serial_no is not None:
            serial = store.get_serial(serial_no)                          # 404
            if raw.get("qty") is not None and to_quantity(raw["qty"], f"lines[{i}].qty") != ONE:
                raise ValidationError(f"line {i}: a serial is shipped with qty 1")
            if serial_no in seen_serials:
                raise ValidationError(f"serial {serial_no!r} appears twice in the shipment")
            seen_serials.add(serial_no)
            if serial.status is SerialStatus.SHIPPED:
                raise ConflictError(f"serial {serial_no!r} was already shipped")
            if serial.status is SerialStatus.SCRAPPED:
                raise ConflictError(f"serial {serial_no!r} is scrapped")
            if not store.genealogy.index.consume_by_po.get(serial.po_id):
                raise ValidationError(                                    # F-05 linkage rule
                    f"serial {serial_no!r} cannot ship: order {serial.po_id!r} has no "
                    "recorded lot consumption")
            parsed.append(ShipmentLine(ship_id, ONE, serial_no=serial_no))
        else:
            lot = store.get_lot(lot_id)                                   # 404
            qty = to_quantity(raw.get("qty"), f"lines[{i}].qty")
            ensure_not_on_hold(lot, "shipped")                            # 409
            lot_totals[lot_id] += qty
            if lot_totals[lot_id] > lot.quantity:
                raise ValidationError(
                    f"shipping {lot_totals[lot_id]} of lot {lot.lot_number!r} exceeds the "
                    f"available {lot.quantity}")
            parsed.append(ShipmentLine(ship_id, qty, lot_id=lot_id))

    # all lines valid -> apply
    shipment = Shipment(ship_id, customer_id, ship_date or store.now().date())
    now = store.now()
    for line in parsed:
        if line.serial_no is not None:
            serial = store.serials[line.serial_no]
            serial.status = SerialStatus.SHIPPED
            link = GenealogyLink(store.new_id(), LinkType.SHIP, ONE, now,
                                 po_id=serial.po_id, serial_no=line.serial_no)
        else:
            lot = store.lots[line.lot_id]
            lot.quantity -= line.qty
            mark_depleted_if_empty(lot)
            link = GenealogyLink(store.new_id(), LinkType.SHIP, line.qty, now,
                                 parent_lot_id=line.lot_id)
        store.genealogy.append(link)
    store.add_shipment(shipment, parsed)
    return shipment
