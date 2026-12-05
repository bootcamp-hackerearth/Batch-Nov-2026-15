
from models import Serial


def generate_serials(prefix, count):
    for number in range(1, count + 1):
        yield f"{prefix}{number:03d}"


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

        prefix = input("Enter Serial Prefix: ").strip()

        if not prefix:
            raise ValueError("Prefix cannot be empty")

        existing = {
            item["serial_no"] for item in data["serials"]
        }

        generated = list(generate_serials(prefix, count))

        if any(number in existing for number in generated):
            print("Serial number already exists!")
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


def view_serials(data):
    if not data["serials"]:
        print("No serials available. Please generate serials first.")
        return

    print("\n--- ALL SERIALS ---")

    for serial in data["serials"]:
        print("--------------------------------")
        print("Serial Number:", serial["serial_no"])
        print("Production Order:", serial["order_id"])
        print("Raw Material Lot:", serial.get("lot_id", "Not Available"))
        print(
            "Status:",
            "Shipped" if serial.get("shipped", False) else "In Stock"
        )


def search_serial(data):
    serial_no = input("Enter Serial Number: ").strip()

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
        print("2. View Serials")
        print("3. Search Serial")
        print("4. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_serials(data)
        elif choice == "2":
            view_serials(data)
        elif choice == "3":
            search_serial(data)
        elif choice == "4":
            break
        else:
            print("Invalid choice")
