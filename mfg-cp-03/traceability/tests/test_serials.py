from datetime import date

import pytest

from traceability.errors import NotFoundError, ValidationError
from traceability.models import LinkType
from traceability.serials.serial import (build_serial, compute_check_digit, parse_serial,
                                         register_serial, validate_serial)


@pytest.mark.parametrize("first,expected", [
    ("FG01" + "20260115" + "000001", 9),     # 1 + 17 + 1 = 19
    ("AB12" + "20261203" + "000042", 5),     # 3 + 16 + 6 = 25
    ("ABCD" + "00000000" + "000000", 0),
    ("9999" + "99999999" + "999999", 2),     # 36 + 72 + 54 = 162 -> 2
])
def test_check_digit_known_values(first, expected):
    assert compute_check_digit(first) == expected


def test_build_serial_format():
    assert build_serial("FG01", date(2026, 1, 15), 1) == "FG01-20260115-000001-9"
    assert build_serial("AB12", date(2026, 12, 3), 42) == "AB12-20261203-000042-5"


def test_valid_serial_parses():
    p = validate_serial("FG01-20260115-000001-9")
    assert (p.product, p.date, p.sequence, p.check) == ("FG01", "20260115", "000001", 9)


def test_t07_wrong_check_digit_is_422(b, store):
    b.po("PO1")
    with pytest.raises(ValidationError) as e:
        register_serial(store, "FG01-20260115-000001-8", "FG01", "PO1")
    assert e.value.http_status == 422 and "check digit" in e.value.message
    assert "FG01-20260115-000001-8" not in store.serials and len(store.genealogy) == 0


@pytest.mark.parametrize("bad", ["", "FG01-20260115-000001", "fg01-20260115-000001-9",
                                 "FG1-20260115-000001-9", "FG01-2026011-000001-9",
                                 "FG01-20261301-000001-9", "FG01-20260115-000001-99", None])
def test_bad_formats_are_422(bad):
    with pytest.raises(ValidationError):
        parse_serial(bad)


def test_register_serial_links_to_order_and_is_unique(b, store):
    b.po("PO1")
    sn = b.serial("PO1")
    assert store.serials[sn].po_id == "PO1"
    link = list(store.genealogy)[0]
    assert (link.link_type, link.po_id, link.serial_no) == (LinkType.PACK, "PO1", sn)
    with pytest.raises(ValidationError):
        register_serial(store, sn, "FG01", "PO1")


def test_register_serial_unknown_order_is_404(store):
    with pytest.raises(NotFoundError):
        register_serial(store, build_serial("FG01", date(2026, 1, 1), 1), "FG01", "NOPE")


def test_build_serial_rejects_bad_product_or_sequence():
    with pytest.raises(ValidationError):
        build_serial("TOOLONG", date(2026, 1, 1), 1)
    with pytest.raises(ValidationError):
        build_serial("FG01", date(2026, 1, 1), 1_000_000)
