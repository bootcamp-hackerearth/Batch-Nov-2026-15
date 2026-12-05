# F-02 [Feature 02: Finished Goods Serialization] & R-08 [Rule 08: Serial Check Digit]
# Format: PRODUCT-YYYYMMDD-NNNNNN-C (example: PROD-20261202-000001-6)
from datetime import datetime


def calculate_check_digit(prefix_text):
    # Loop through each character and sum all digits found
    digit_total = 0
    for ch in prefix_text:
        if ch.isdigit():
            digit_total += int(ch)
    return digit_total % 10  # last digit of the sum (modulo 10)


def is_valid_serial(serial_no):
    if not isinstance(serial_no, str):
        return False

    # Split serial tag into 4 parts using "-"
    parts = serial_no.strip().split("-")
    if len(parts) != 4:
        return False

    product, mfg_date, seq_num, check_char = parts

    # Check basic length and digit rules for each part
    if not product.isalnum() or len(product) == 0:
        return False
    if len(mfg_date) != 8 or not mfg_date.isdigit():
        return False
    if len(seq_num) != 6 or not seq_num.isdigit():
        return False
    if len(check_char) != 1 or not check_char.isdigit():
        return False

    # Reject impossible calendar dates (e.g., month 13, day 99, non-leap Feb 29)
    try:
        datetime.strptime(mfg_date, "%Y%m%d")
    except ValueError:
        return False

    # Rebuild the first 3 parts and verify the check digit
    base_serial = f"{product}-{mfg_date}-{seq_num}"
    expected_digit = calculate_check_digit(base_serial)
    return int(check_char) == expected_digit


def create_serial_record(serials_by_id, lots_by_id, fin_id, prefix):
    clean_fin_id = fin_id.strip().upper()
    clean_prefix = prefix.strip().upper()

    # Reject serial generation for non-existent lots
    lot = lots_by_id.get(clean_fin_id)
    if lot is None:
        raise ValueError(f"Rejected (404 [Not Found]): Finished lot {clean_fin_id} does not exist")

    # Block serialization if lot is on hold (R-02 [Rule 02: Hold Block])
    if lot.get("status") == "hold":
        raise ValueError("Blocked (409 [Hold Conflict]): Cannot generate serials for a lot on hold")

    check = calculate_check_digit(clean_prefix)
    serial_no = f"{clean_prefix}-{check}"

    if not is_valid_serial(serial_no):
        raise ValueError(
            "Rejected (422 [Invalid Serial]): Use PRODUCT-YYYYMMDD-NNNNNN with a valid calendar date"
        )

    # Enforce unique serial numbers (R-08 [Rule 08: Serial Uniqueness])
    if serial_no in serials_by_id:
        raise ValueError(f"Rejected (409 [Duplicate Serial]): Serial {serial_no} already exists")

    record = {"serial_no": serial_no, "lot_id": clean_fin_id}
    serials_by_id[serial_no] = record
    lot.setdefault("serial_numbers", []).append(serial_no)
    return record


# Quick test run when executing this file directly
if __name__ == "__main__":
    valid_tag = "PROD-20261202-000001-6"    # digit sum = 16 -> 16 % 10 = 6 (valid)
    bad_tag = "PROD-20261202-000001-9"      # wrong check digit -> fails T-07 [Test 07]

    print(f"{valid_tag} -> Valid? {is_valid_serial(valid_tag)}")
    print(f"{bad_tag} -> Valid? {is_valid_serial(bad_tag)}")