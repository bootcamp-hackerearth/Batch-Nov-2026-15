"""Tests for serial check-digit calculation and validation."""
import pytest

from traceability.serials.check_digit import (
    calculate_check_digit,
    validate_serial,
)


def test_calculate_check_digit():
    prefix = "ITEM01-20261203-000123"

    assert calculate_check_digit(prefix) == 3


def test_calculate_check_digit_without_digits():
    with pytest.raises(ValueError):
        calculate_check_digit("PRODUCT")



def test_validate_correct_serial():
    serial = "ITEM01-20261203-000123-3"

    assert validate_serial(serial) is True


def test_validate_incorrect_check_digit():
    serial = "ITEM01-20261203-000123-9"

    assert validate_serial(serial) is False


def test_validate_invalid_date():
    serial = "ITEM01-20261345-000123-4"

    assert validate_serial(serial) is False


def test_validate_invalid_sequence_length():
    serial = "ITEM01-20261203-123-4"

    assert validate_serial(serial) is False


def test_validate_missing_check_digit():
    serial = "ITEM01-20261203-000123"

    assert validate_serial(serial) is False


def test_validate_invalid_product_code():
    serial = "ITEM@01-20261203-000123-4"

    assert validate_serial(serial) is False