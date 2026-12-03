
from serials.check_digit import (
    calculate_check_digit,
    validate_serial
)

check_digit = calculate_check_digit("1234", "20261203", "000025")
assert check_digit == "3"


print("Check digit calculation: PASSED")

valid_serial = f"1234-20261203-000025-{check_digit}"

assert validate_serial(valid_serial) is True
print("Valid serial: PASSED")

invalid_serial = "1234-20261203-000025-0"

assert validate_serial(invalid_serial) is False
print("Invalid check digit: PASSED")

assert validate_serial("1234-20261303-000025-9") is False
print("Invalid date: PASSED")
