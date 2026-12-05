
from models import Serial
from datetime import datetime
import re


# TDD Section 19 configuration
SERIAL_PREFIX_LENGTH = 4


def calculate_check_digit(serial_without_check):
    digits = re.sub(r"[^0-9]", "", serial_without_check)

    total = sum(int(digit) for digit in digits)

    return str(total % 10)


def generate_serials(product_code, count):
    product_code = product_code.strip().upper()

    if (
        not product_code.isalnum()
        or len(product_code) != SERIAL_PREFIX_LENGTH
    ):
        raise ValueError(
            f"Product code must contain exactly "
            f"{SERIAL_PREFIX_LENGTH} alphanumeric characters"
        )

    if count <= 0:
        raise ValueError("Count must be positive")

    production_date = datetime.now().strftime("%Y%m%d")

    for number in range(1, count + 1):
        sequence = f"{number:06d}"

        serial_without_check = (
            f"{product_code}-{production_date}-{sequence}"
        )

        check_digit = calculate_check_digit(serial_without_check)

        yield f"{serial_without_check}-{check_digit}"


def validate_serial(serial_no):
    parts = serial_no.split("-")

    if len(parts) != 4:
        return False

    product_code, date_part, sequence, check_digit = parts

    # Product code must contain exactly 4 alphanumeric characters
    if (
        not product_code.isalnum()
        or len(product_code) != SERIAL_PREFIX_LENGTH
    ):
        return False

    if not date_part.isdigit() or len(date_part) != 8:
        return False

    if not sequence.isdigit() or len(sequence) != 6:
        return False

    if not check_digit.isdigit() or len(check_digit) != 1:
        return False

    try:
        datetime.strptime(date_part, "%Y%m%d")
    except ValueError:
        return False

    serial_without_check = (
        f"{product_code}-{date_part}-{sequence}"
    )

    expected_digit = calculate_check_digit(serial_without_check)

    return check_digit == expected_digit


def create_serials(data):
    order_id = input("Enter Production Order ID: ").strip()

    order = next(
        (item for item in data["orders"]
         if item["order_id"] == order_id),
        None
    )

    if order is None:
        print("Production order not found")
        return

    try:
        count = int(input("Enter number of serials: "))

        if count <= 0:
            raise ValueError("Count must be positive")

        product_code = input("Enter Product Code: ").strip().upper()

        if (
            not product_code.isalnum()
            or len(product_code) != SERIAL_PREFIX_LENGTH
        ):
            raise ValueError(
                f"Product Code must contain exactly "
                f"{SERIAL_PREFIX_LENGTH} alphanumeric characters"
            )

        existing = {
            item["serial_no"] for item in data["serials"]
        }

        generated = list(generate_serials(product_code, count))

        if any(number in existing for number in generated):
            print("Serial number already exists!")
            return

        for number in generated:
            if not validate_serial(number):
                print("Invalid serial number:", number)
                return

        for number in generated:
            serial = Serial(number, order_id)

            data["serials"].append({
                "serial_no": serial.serial_no,
                "order_id": serial.order_id,
                "lot_id": order["lot_id"],
                "shipped": False
            })

            print("Generated:", number)

        print("Serials generated successfully!")

    except ValueError as error:
        print("Invalid input:", error)


def register_serial(data):
    serial_no = input(
        "Enter Serial Number to Register: "
    ).strip().upper()

    if not validate_serial(serial_no):
        print(
            "Registration rejected: Invalid serial number, "
            "product code length, or check digit!"
        )
        return

    existing = {
        item["serial_no"] for item in data["serials"]
    }

    if serial_no in existing:
        print("Registration rejected: Serial number already exists!")
        return

    order_id = input("Enter Production Order ID: ").strip()

    order = next(
        (item for item in data["orders"]
         if item["order_id"] == order_id),
        None
    )

    if order is None:
        print("Registration rejected: Production order not found!")
        return

    serial = Serial(serial_no, order_id)

    data["serials"].append({
        "serial_no": serial.serial_no,
        "order_id": serial.order_id,
        "lot_id": order["lot_id"],
        "shipped": False
    })

    print("Serial registered successfully!")


def view_serials(data):
    if not data["serials"]:
        print("No serials available. Please generate serials first.")
        return

    print("\n--- ALL SERIALS ---")

    for serial in data["serials"]:
        print("--------------------------------")
        print("Serial Number:", serial["serial_no"])
        print("Production Order:", serial["order_id"])
        print(
            "Raw Material Lot:",
            serial.get("lot_id", "Not Available")
        )
        print(
            "Status:",
            "Shipped" if serial.get("shipped", False) else "In Stock"
        )


def search_serial(data):
    serial_no = input("Enter Serial Number: ").strip().upper()

    for serial in data["serials"]:
        if serial["serial_no"] == serial_no:
            print("\nSerial Found:")
            print(serial)
            return

    print("Serial not found")


def serial_menu(data):
    while True:
        print("\n--- SERIAL MANAGEMENT ---")
        print("1. Generate Serials")
        print("2. Manual Serial Registration")
        print("3. View Serials")
        print("4. Search Serial")
        print("5. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_serials(data)
        elif choice == "2":
            register_serial(data)
        elif choice == "3":
            view_serials(data)
        elif choice == "4":
            search_serial(data)
        elif choice == "5":
            break
        else:
            print("Invalid choice")
