import pytest

from traceability.serials.serial import calculate_check_digit, is_valid_serial


@pytest.mark.parametrize(
    ("serial_no", "expected"),
    [
        ("PROD-20261202-000001-6", True),
        ("GEARX-20261203-000001-7", True),
        ("PROD-20261202-000001-9", False),
        ("PROD-202612-000001-6", False),
        ("PROD-20261202-0001-6", False),
        ("INVALID-SERIAL", False),
    ],
)
def test_t07_serial_check_digit_validation(serial_no, expected):
    assert calculate_check_digit("PROD-20261202-000001") == 6
    assert is_valid_serial(serial_no) is expected