from models import Serial
from datetime import datetime
import re


# TDD Section 19 configuration

SERIAL_PREFIX_LENGTH = 4

# CALCULATING CHECK DIGIT

def calculate_check_digit(serial_without_check):
    digits = re.sub(r"[^0-9]", "", serial_without_check)
    total = sum(int(digit) for digit in digits)
    return str(total % 10)

# GENERATING SERIALS - (FINISHED PRODUCT ID)

def generate_serials(product_code, count):
    product_code = product_code.strip().upper()

    if (
        not product_code.isalnum()
        or len(product_code) != SERIAL_PREFIX_LENGTH
    ):
        raise ValueError(
            "Product code must contain exactly "
            "{} alphanumeric characters".format(SERIAL_PREFIX_LENGTH)
        )

    if count <= 0:
        raise ValueError("Count must be positive")

    production_date = datetime.now().strftime("%Y%m%d")

    for number in range(1, count + 1):
        sequence = "{:06d}".format(number)

        serial_without_check = (
            "{}-{}-{}".format(
                product_code,
                production_date,
                sequence
            )
        )

        check_digit = calculate_check_digit(serial_without_check)

        yield "{}-{}".format(
            serial_without_check,
            check_digit
        )

# VALIDATE SERIAL

def validate_serial(serial_no):
    parts = serial_no.split("-")

    if len(parts) != 4:
        return False

    product_code, date_part, sequence, check_digit = parts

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
        "{}-{}-{}".format(product_code, date_part, sequence)
    )

    expected_digit = calculate_check_digit(serial_without_check)

    return check_digit == expected_digit

# DISPLAY IN TABLE FORMAT

def display_serial_table(serials):
    print("\n" + "=" * 100)
    print("                         SERIAL INVENTORY")
    print("=" * 100)

    print(
        "{:<5} {:<35} {:<18} {:<18} {:<15}".format(
            "No.",
            "SERIAL NUMBER",
            "ORDER ID",
            "LOT ID",
            "STATUS"
        )
    )

    print("-" * 100)

    for index, serial in enumerate(serials, start=1):
        status = (
            "Shipped"
            if serial.get("shipped", False)
            else "In Stock"
        )

        print(
            "{:<5} {:<35} {:<18} {:<18} {:<15}".format(
                index,
                serial.get("serial_no", "N/A"),
                serial.get("order_id", "N/A"),
                serial.get("lot_id", "N/A"),
                status
            )
        )

    print("=" * 100)
    print("Total Serials:", len(serials))

# CREATING SERIALS (FINISHED PRODUCT)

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

        product_code = input(
            "Enter Product Code: "
        ).strip().upper()

        if (
            not product_code.isalnum()
            or len(product_code) != SERIAL_PREFIX_LENGTH
        ):
            raise ValueError(
                "Product Code must contain exactly "
                "{} alphanumeric characters".format(
                    SERIAL_PREFIX_LENGTH
                )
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

        new_serials = []

        for number in generated:
            serial = Serial(number, order_id)

            record = {
                "serial_no": serial.serial_no,
                "order_id": serial.order_id,
                "lot_id": order["lot_id"],
                "shipped": False
            }

            data["serials"].append(record)
            new_serials.append(record)

        print("\n" + "=" * 100)
        print("                   SERIALS GENERATED SUCCESSFULLY")
        print("=" * 100)
        print("Production Order ID :", order_id)
        print("Raw Material Lot ID :", order["lot_id"])
        print("Product Code        :", product_code)
        print("Total Generated     :", len(new_serials))

        display_serial_table(new_serials)

    except ValueError as error:
        print("Invalid input:", error)

# REGISTERING SERIALS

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

    record = {
        "serial_no": serial.serial_no,
        "order_id": serial.order_id,
        "lot_id": order["lot_id"],
        "shipped": False
    }

    data["serials"].append(record)

    print("\n" + "=" * 85)
    print("                  SERIAL REGISTERED SUCCESSFULLY")
    print("=" * 85)

    display_serial_table([record])

# VIEW SERIALS

def view_serials(data):
    if not data["serials"]:
        print("No serials available. Please generate serials first.")
        return

    display_serial_table(data["serials"])


def search_serial(data):
    if not data["serials"]:
        print("No serials available.")
        return

    serial_no = input("Enter Serial Number: ").strip().upper()

    matches = [
        serial for serial in data["serials"]
        if serial.get("serial_no", "").upper() == serial_no
    ]

    if not matches:
        print("Serial not found")
        return

    print("\nSerial Search Result:")
    display_serial_table(matches)

# SERIAL MENU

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
