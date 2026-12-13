from datetime import datetime, timezone

# DISPLAY IN A TABLE FORMAT

def display_table(headers, rows):
    if not rows:
        print("No records found.")
        return

    widths = []

    for index, header in enumerate(headers):
        max_width = max(
            len(str(row[index])) for row in rows
        )
        widths.append(max(len(header), max_width))

    border = "+" + "+".join(
        "-" * (width + 2) for width in widths
    ) + "+"

    print(border)

    print(
        "| " + " | ".join(
            header.ljust(widths[index])
            for index, header in enumerate(headers)
        ) + " |"
    )

    print(border)

    for row in rows:
        print(
            "| " + " | ".join(
                str(value).ljust(widths[index])
                for index, value in enumerate(row)
            ) + " |"
        )

    print(border)


# FIND LOT

def find_lot(data, lot_id):
    return next(
        (
            item for item in data.get("lots", [])
            if item.get("lot_id") == lot_id
        ),
        None
    )


# LOT HOLD FUNCTION

def hold_lot(data):
    lot_id = input("Enter Lot ID: ").strip()

    lot = find_lot(data, lot_id)

    if lot is None:
        print("\nLot not found!")
        return

    if lot.get("status", "Available") == "Hold":
        print("\nLot is already on hold.")
        return

    if lot.get("status") == "Consumed":
        print("\nConsumed lot cannot be placed on hold.")
        return

    reason = input("Enter Hold Reason: ").strip()

    if not reason:
        print("\nHold reason is mandatory!")
        return

    hold_date = datetime.now(timezone.utc).isoformat()

    lot["status"] = "Hold"
    lot["hold_reason"] = reason
    lot["hold_date"] = hold_date

    print("\n" + "=" * 65)
    print("                  LOT HOLD SUCCESSFUL")
    print("=" * 65)

    display_table(
        ["FIELD", "DETAILS"],
        [
            ["Lot ID", lot_id],
            ["Material", lot.get("material", "N/A")],
            ["Quantity", lot.get("quantity", "N/A")],
            ["Status", "Hold"],
            ["Hold Reason", reason],
            ["Hold Date", hold_date]
        ]
    )

    print("=" * 65)


# RELEASE LOT 

def release_lot(data):
    lot_id = input("Enter Lot ID: ").strip()

    lot = find_lot(data, lot_id)

    if lot is None:
        print("\nLot not found!")
        return

    if lot.get("status", "Available") != "Hold":
        print("\nLot is not currently on hold.")
        return

    approval_ref = input(
        "Enter Quality Approval Reference: "
    ).strip()

    if not approval_ref:
        print("\nQuality approval reference is mandatory!")
        return

    release_date = datetime.now(timezone.utc).isoformat()

    lot["status"] = "Available"
    lot["quality_approval_ref"] = approval_ref
    lot["release_date"] = release_date

    print("\n" + "=" * 65)
    print("                 LOT RELEASE SUCCESSFUL")
    print("=" * 65)

    display_table(
        ["FIELD", "DETAILS"],
        [
            ["Lot ID", lot_id],
            ["Material", lot.get("material", "N/A")],
            ["Status", "Available"],
            ["Quality Approval", approval_ref],
            ["Release Date", release_date]
        ]
    )

    print("=" * 65)


# VIEWING LOT

def view_lot_status(data):
    lots = data.get("lots", [])

    if not lots:
        print("\nNo lots available.")
        return

    print("\n" + "=" * 100)
    print("                         LOT STATUS")
    print("=" * 100)

    rows = []

    for index, lot in enumerate(lots, start=1):
        rows.append([
            index,
            lot.get("lot_id", "N/A"),
            lot.get("material", "N/A"),
            lot.get("quantity", "N/A"),
            lot.get("unit", "N/A"),
            lot.get("status", "Available")
        ])

    display_table(
        [
            "NO.",
            "LOT ID",
            "MATERIAL",
            "QUANTITY",
            "UNIT",
            "STATUS"
        ],
        rows
    )

    print("=" * 100)

    lot_id = input(
        "\nEnter Lot ID to view details (or press Enter to go back): "
    ).strip()

    if not lot_id:
        return

    lot = find_lot(data, lot_id)

    if lot is None:
        print("\nLot not found!")
        return

    print("\n" + "=" * 75)
    print("                       LOT DETAILS")
    print("=" * 75)

    details = [
        ["Lot ID", lot.get("lot_id", "N/A")],
        ["Material", lot.get("material", "N/A")],
        ["Item ID", lot.get("item_id", "N/A")],
        ["Lot Number", lot.get("lot_number", "N/A")],
        ["Quantity", lot.get("quantity", "N/A")],
        ["Unit", lot.get("unit", "N/A")],
        ["Status", lot.get("status", "Available")],
        ["Hold Reason", lot.get("hold_reason", "N/A")],
        ["Hold Date", lot.get("hold_date", "N/A")],
        [
            "Quality Approval",
            lot.get("quality_approval_ref", "N/A")
        ],
        ["Release Date", lot.get("release_date", "N/A")]
    ]

    display_table(["FIELD", "DETAILS"], details)

    print("=" * 75)


# HOLD / RELEASE MENU

def hold_menu(data):
    while True:
        print("\n" + "=" * 45)
        print("              HOLD / RELEASE LOT")
        print("=" * 45)
        print("1. Hold Lot")
        print("2. Release Lot")
        print("3. View Lot Status")
        print("4. Back")
        print("=" * 45)

        choice = input("Enter choice: ").strip()

        if choice == "1":
            hold_lot(data)

        elif choice == "2":
            release_lot(data)

        elif choice == "3":
            view_lot_status(data)

        elif choice == "4":
            break

        else:
            print("\nInvalid choice! Please try again.")
