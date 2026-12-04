"""F-02 Serial numbers: PRODUCT-YYYYMMDD-NNNNNN-C (R-08).

Check digit C = (sum of every digit in PRODUCT + YYYYMMDD + NNNNNN) mod 10.
Letters in the product code are ignored; only its digits count.
"""
from __future__ import annotations

import re
from decimal import Decimal
from datetime import date, datetime
from typing import NamedTuple, Optional

from .. import config
from ..errors import ValidationError
from ..models import GenealogyLink, LinkType, Serial


class ParsedSerial(NamedTuple):
    product: str
    date: str
    sequence: str
    check: int


def compute_check_digit(first_part: str) -> int:
    """Pure: sum of all digits in the first part, modulo 10."""
    return sum(int(ch) for ch in first_part if ch.isdigit()) % 10


def build_serial(product: str, on: date, sequence: int,
                 prefix_length: Optional[int] = None) -> str:
    n = prefix_length or config.settings.serial_prefix_length
    if len(product) != n or not re.fullmatch(r"[A-Z0-9]+", product):
        raise ValidationError(f"product code must be {n} characters A-Z/0-9")
    if not 0 <= sequence <= 999999:
        raise ValidationError("sequence must be between 0 and 999999")
    first = f"{product}{on:%Y%m%d}{sequence:06d}"
    return f"{product}-{on:%Y%m%d}-{sequence:06d}-{compute_check_digit(first)}"


def parse_serial(serial_no: str, prefix_length: Optional[int] = None) -> ParsedSerial:
    n = prefix_length or config.settings.serial_prefix_length
    m = re.fullmatch(rf"([A-Z0-9]{{{n}}})-(\d{{8}})-(\d{{6}})-(\d)", serial_no or "")
    if not m:
        raise ValidationError(
            f"serial {serial_no!r} must match PRODUCT({n})-YYYYMMDD-NNNNNN-C")
    try:
        datetime.strptime(m.group(2), "%Y%m%d")
    except ValueError:
        raise ValidationError(f"serial {serial_no!r} contains an invalid date") from None
    return ParsedSerial(m.group(1), m.group(2), m.group(3), int(m.group(4)))


def validate_serial(serial_no: str, prefix_length: Optional[int] = None) -> ParsedSerial:
    """Raises ValidationError (422) for a bad format or a wrong check digit."""
    p = parse_serial(serial_no, prefix_length)
    expected = compute_check_digit(p.product + p.date + p.sequence)
    if p.check != expected:
        raise ValidationError(
            f"invalid check digit for {serial_no!r}: expected {expected}, got {p.check}",
            details={"expected": expected})
    return p


def register_serial(store, serial_no, item_id, po_id, produced_at=None) -> Serial:
    from ..validation import clean_text
    serial_no = clean_text(serial_no, "serial_no")
    item_id = clean_text(item_id, "item_id")
    validate_serial(serial_no)                                  # R-08
    po = store.get_production_order(clean_text(po_id, "po_id"))
    serial = store.add_serial(Serial(serial_no, item_id, po.po_id,
                                     produced_at or store.now()))
    store.genealogy.append(GenealogyLink(                        # links serial -> order
        link_id=store.new_id(), link_type=LinkType.PACK, qty=Decimal("1.000"), created_at=store.now(),
        po_id=po.po_id, serial_no=serial_no))
    return serial
