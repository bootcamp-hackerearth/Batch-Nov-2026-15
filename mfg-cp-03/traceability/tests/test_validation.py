from decimal import Decimal

import pytest

from traceability.errors import ValidationError
from traceability.validation import clean_text, to_operation_seq, to_quantity


def test_clean_text_strips_and_handles_optional():
    assert clean_text("  A1 ", "f") == "A1"
    assert clean_text("   ", "f", required=False) is None
    assert clean_text(None, "f", required=False) is None


@pytest.mark.parametrize("value", [None, "", "  ", 5])
def test_clean_text_required_rejects(value):
    with pytest.raises(ValidationError):
        clean_text(value, "f")


@pytest.mark.parametrize("value,expected", [(5, "5.000"), ("2.5", "2.500"), (Decimal("1.234"), "1.234")])
def test_quantity_accepts(value, expected):
    assert to_quantity(value) == Decimal(expected)


@pytest.mark.parametrize("value", [-1, 0, "abc", None, True, "1.2345", float("nan"), 10**10])
def test_quantity_rejects(value):
    with pytest.raises(ValidationError):
        to_quantity(value)


def test_quantity_zero_allowed_when_requested():
    assert to_quantity(0, allow_zero=True) == 0


@pytest.mark.parametrize("value,ok", [(10, True), ("20", True), (0, False), (-1, False),
                                      (1.5, False), (True, False), (None, False)])
def test_operation_seq(value, ok):
    if ok:
        assert to_operation_seq(value) == int(value)
    else:
        with pytest.raises(ValidationError):
            to_operation_seq(value)
