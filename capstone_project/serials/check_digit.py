
from datetime import datetime


def calculate_check_digit(product_part, date_part, sequence):
    first_part = f"{product_part}{date_part}{sequence}"

    if not first_part.isdigit():
        raise ValueError("Serial number parts must contain digits only")

    return str(sum(int(digit) for digit in first_part) % 10)


def validate_serial(serial_no):
    if not isinstance(serial_no, str):
        return False

    parts = serial_no.split("-")

    if len(parts) != 4:
        return False

    product_part, date_part, sequence, actual_check_digit = parts

    if not (
        product_part.isdigit()
        and len(product_part) == 4
        and date_part.isdigit()
        and len(date_part) == 8
        and sequence.isdigit()
        and len(sequence) == 6
        and actual_check_digit.isdigit()
        and len(actual_check_digit) == 1
    ):
        return False

    try:
        datetime.strptime(date_part, "%Y%m%d")
    except ValueError:
        return False

    expected_check_digit = calculate_check_digit(
        product_part,
        date_part,
        sequence
    )

    return actual_check_digit == expected_check_digit
