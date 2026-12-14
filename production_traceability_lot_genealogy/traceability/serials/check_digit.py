"""Serial number check-digit calculation and validation."""

import re
from datetime import datetime


def calculate_check_digit(serial_prefix: str) -> int:
    """
    Calculate the check digit from the digits in a serial prefix.

    The prefix contains the product code, production date,
    and sequence number, without the final check digit.
    """

    digits = re.findall(r"\d", serial_prefix)

    if not digits:
        raise ValueError("Serial prefix must contain digits")

    digit_sum = sum(int(digit) for digit in digits)

    return digit_sum % 10


def validate_serial(serial_number: str) -> bool:
    """
    Validate the serial number format and its check digit.

    Expected format:
        PRODUCT-YYYYMMDD-NNNNNN-C
    """

    if not isinstance(serial_number, str):
        return False

    parts = serial_number.split("-")

    if len(parts) != 4:
        return False

    product_code, production_date, sequence, check_digit = parts

    # Validate the product code.
    if not re.fullmatch(r"[A-Za-z0-9]+", product_code):
        return False

    # Validate the production date format and actual date.
    if not re.fullmatch(r"\d{8}", production_date):
        return False

    try:
        datetime.strptime(production_date, "%Y%m%d")
    except ValueError:
        return False

    # Validate the six-digit sequence number.
    if not re.fullmatch(r"\d{6}", sequence):
        return False

    # The check digit must be exactly one digit.
    if not re.fullmatch(r"\d", check_digit):
        return False

    serial_prefix = (
        f"{product_code}-{production_date}-{sequence}"
    )

    expected_check_digit = calculate_check_digit(serial_prefix)

    return int(check_digit) == expected_check_digit