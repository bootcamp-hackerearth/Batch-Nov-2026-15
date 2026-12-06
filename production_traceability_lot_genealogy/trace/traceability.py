from collections import defaultdict, deque

# DISPLAY TABLE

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


# GENEALOGY INDEXES (FAMILY TREE)

def build_genealogy_indexes(data):
    children_by_parent = defaultdict(list)
    parents_by_child = defaultdict(list)

    for link in data.get("genealogy_links", []):
        parent_id = link.get("parent_lot_id")
        child_id = link.get("child_lot_id")

        if parent_id and child_id:
            children_by_parent[parent_id].append(child_id)
            parents_by_child[child_id].append(parent_id)

    return children_by_parent, parents_by_child


# SERIAL AND ORDER LOT RELATIONS

def get_serial_lot_ids(serial):
    lot_ids = set(serial.get("lot_ids", []))

    if serial.get("lot_id"):
        lot_ids.add(serial["lot_id"])

    return lot_ids


def get_order_lot_ids(data, order):
    lot_ids = set(order.get("lot_ids", []))

    if order.get("lot_id"):
        lot_ids.add(order["lot_id"])

    order_id = order.get("order_id")

    for record in data.get("consumptions", []):
        if record.get("production_order") == order_id:
            if record.get("lot_id"):
                lot_ids.add(record["lot_id"])

    return lot_ids


# FORWARD GENEALOGY TRAVERSAL

def get_descendant_lots(data, starting_lot_id, indexes=None):
    if indexes is None:
        indexes = build_genealogy_indexes(data)

    children_by_parent, _ = indexes

    reached = {starting_lot_id}
    queue = deque([starting_lot_id])

    while queue:
        current_id = queue.popleft()

        for child_id in children_by_parent.get(current_id, []):
            if child_id not in reached:
                reached.add(child_id)
                queue.append(child_id)

    return reached


# BACKWARD GENEALOGY TRAVERSAL

def get_ancestor_lots(data, starting_lot_ids, indexes=None):
    if indexes is None:
        indexes = build_genealogy_indexes(data)

    _, parents_by_child = indexes

    reached = set(starting_lot_ids)
    queue = deque(starting_lot_ids)

    while queue:
        current_id = queue.popleft()

        for parent_id in parents_by_child.get(current_id, []):
            if parent_id not in reached:
                reached.add(parent_id)
                queue.append(parent_id)

    return reached


# FIND AFFECTED ORDERS AND SERIALS


def get_affected_records(data, reached_lot_ids):
    affected_order_ids = set()

    for order in data.get("orders", []):
        order_lots = get_order_lot_ids(data, order)

        if order_lots.intersection(reached_lot_ids):
            affected_order_ids.add(order["order_id"])

    affected_serials = []

    for serial in data.get("serials", []):
        serial_lots = get_serial_lot_ids(serial)

        if (
            serial_lots.intersection(reached_lot_ids)
            or serial.get("order_id") in affected_order_ids
        ):
            affected_serials.append(serial)

    return affected_order_ids, affected_serials



# BACKWARD TRACE

def backward_trace(data):
    serial_no = input(
        "Enter Finished Product Serial Number: "
    ).strip()

    serial = next(
        (item for item in data.get("serials", [])
         if item.get("serial_no") == serial_no),
        None
    )

    if serial is None:
        print("Serial not found")
        return

    order = next(
        (item for item in data.get("orders", [])
         if item.get("order_id") == serial.get("order_id")),
        None
    )

    lot_ids = get_serial_lot_ids(serial)

    if order:
        lot_ids.update(get_order_lot_ids(data, order))

    if not lot_ids:
        print("No raw material lots linked to this serial")
        return

    indexes = build_genealogy_indexes(data)

    all_lot_ids = get_ancestor_lots(
        data,
        lot_ids,
        indexes
    )

    print("\n" + "=" * 85)
    print("                         BACKWARD TRACE")
    print("=" * 85)

    print("Serial Number   :", serial_no)
    print("Production Order:", serial.get("order_id", "N/A"))

    print("\nRAW MATERIAL AND PARENT LOTS")

    rows = []

    for current_id in sorted(all_lot_ids):
        lot = next(
            (item for item in data.get("lots", [])
             if item.get("lot_id") == current_id),
            None
        )

        if lot:
            rows.append([
                lot.get("lot_id", "N/A"),
                lot.get("material", "N/A"),
                lot.get("item_id", "N/A"),
                lot.get("lot_number", "N/A"),
                lot.get("quantity", "N/A"),
                lot.get("status", "N/A")
            ])
        else:
            rows.append([
                current_id,
                "Not Found",
                "-",
                "-",
                "-",
                "-"
            ])

    display_table(
        [
            "LOT ID",
            "MATERIAL",
            "ITEM ID",
            "LOT NUMBER",
            "QUANTITY",
            "STATUS"
        ],
        rows
    )

    print("=" * 85)


# FORWARD TRACE

def forward_trace(data):
    lot_id = input("Enter Raw Material Lot ID: ").strip()

    lot = next(
        (item for item in data.get("lots", [])
         if item.get("lot_id") == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    indexes = build_genealogy_indexes(data)

    reached_lot_ids = get_descendant_lots(
        data,
        lot_id,
        indexes
    )

    order_ids, affected_serials = get_affected_records(
        data,
        reached_lot_ids
    )

    print("\n" + "=" * 85)
    print("                          FORWARD TRACE")
    print("=" * 85)

    print("Starting Raw Material Lot:", lot_id)

    print("\nREACHED LOTS")

    lot_rows = []

    for current_id in sorted(reached_lot_ids):
        current_lot = next(
            (item for item in data.get("lots", [])
             if item.get("lot_id") == current_id),
            None
        )

        if current_lot:
            lot_rows.append([
                current_id,
                current_lot.get("material", "N/A"),
                current_lot.get("quantity", "N/A"),
                current_lot.get("unit", "N/A"),
                current_lot.get("status", "N/A")
            ])

    display_table(
        ["LOT ID", "MATERIAL", "QUANTITY", "UNIT", "STATUS"],
        lot_rows
    )

    print("\nAFFECTED PRODUCTION ORDERS")

    order_rows = [
        [order_id]
        for order_id in sorted(order_ids)
    ]

    display_table(["PRODUCTION ORDER ID"], order_rows)

    print("\nAFFECTED SERIALS")

    serial_rows = []

    for serial in affected_serials:
        serial_rows.append([
            serial.get("serial_no", "N/A"),
            serial.get("order_id", "N/A"),
            "Shipped" if serial.get("shipped", False)
            else "Not Shipped"
        ])

    display_table(
        ["SERIAL NUMBER", "ORDER ID", "STATUS"],
        serial_rows
    )

    shipment_ids = set()
    customer_ids = set()

    for serial in affected_serials:
        for shipment in data.get("shipments", []):
            if shipment.get("serial_no") == serial.get("serial_no"):
                shipment_ids.add(shipment.get("shipment_id"))

                customer_id = shipment.get("customer_id")

                if customer_id:
                    customer_ids.add(customer_id)

    print("\nAFFECTED SHIPMENTS")

    shipment_rows = [
        [shipment_id]
        for shipment_id in sorted(shipment_ids)
    ]

    display_table(["SHIPMENT ID"], shipment_rows)

    print("\nAFFECTED CUSTOMERS")

    customer_rows = [
        [customer_id]
        for customer_id in sorted(customer_ids)
    ]

    display_table(["CUSTOMER ID"], customer_rows)

    print("=" * 85)



# RECALL SCOPE


def recall_scope(data):
    lot_id = input("Enter Defective Lot ID: ").strip()

    lot = next(
        (item for item in data.get("lots", [])
         if item.get("lot_id") == lot_id),
        None
    )

    if lot is None:
        print("Lot not found")
        return

    indexes = build_genealogy_indexes(data)

    reached_lot_ids = get_descendant_lots(
        data,
        lot_id,
        indexes
    )

    order_ids, affected_serials = get_affected_records(
        data,
        reached_lot_ids
    )

    print("\n" + "=" * 85)
    print("                           RECALL SCOPE")
    print("=" * 85)

    print("Defective Lot:", lot_id)

    print("\nREACHED LOTS")

    lot_rows = []

    for current_id in sorted(reached_lot_ids):
        current_lot = next(
            (item for item in data.get("lots", [])
             if item.get("lot_id") == current_id),
            None
        )

        if current_lot:
            lot_rows.append([
                current_id,
                current_lot.get("material", "N/A"),
                current_lot.get("quantity", "N/A"),
                current_lot.get("status", "N/A")
            ])

    display_table(
        ["LOT ID", "MATERIAL", "QUANTITY", "STATUS"],
        lot_rows
    )

    print("\nAFFECTED PRODUCTION ORDERS")

    order_rows = [
        [order_id]
        for order_id in sorted(order_ids)
    ]

    display_table(["PRODUCTION ORDER ID"], order_rows)

    print("\nAFFECTED SERIALS")

    serial_rows = []

    for serial in affected_serials:
        serial_rows.append([
            serial.get("serial_no", "N/A"),
            serial.get("order_id", "N/A"),
            "Shipped" if serial.get("shipped", False)
            else "Not Shipped"
        ])

    display_table(
        ["SERIAL NUMBER", "ORDER ID", "STATUS"],
        serial_rows
    )

    shipment_ids = set()
    customers = set()

    for serial in affected_serials:
        for shipment in data.get("shipments", []):
            if shipment.get("serial_no") == serial.get("serial_no"):
                shipment_ids.add(shipment.get("shipment_id"))

                customer_id = shipment.get("customer_id")

                if customer_id:
                    customers.add(customer_id)

    print("\nAFFECTED SHIPMENTS")

    shipment_rows = [
        [shipment_id]
        for shipment_id in sorted(shipment_ids)
    ]

    display_table(["SHIPMENT ID"], shipment_rows)

    print("\nAFFECTED CUSTOMERS")

    customer_rows = [
        [customer_id]
        for customer_id in sorted(customers)
    ]

    display_table(["CUSTOMER ID"], customer_rows)

    # CALCULATING REMAINING STOCKS
    
    available_lots = [
        item for item in data.get("lots", [])
        if item.get("lot_id") in reached_lot_ids
        and item.get("status", "Available") == "Available"
    ]

    in_stock_qty = sum(
        float(item.get("quantity", 0))
        for item in available_lots
    )

    shipped_count = sum(
        1 for serial in affected_serials
        if serial.get("shipped", False)
    )

    print("\n" + "=" * 85)
    print("                         RECALL SUMMARY")
    print("=" * 85)

    summary_rows = [
        ["Total Affected Products", len(affected_serials)],
        ["Shipped Products", shipped_count],
        ["In-Stock Quantity", in_stock_qty]
    ]

    display_table(
        ["DESCRIPTION", "VALUE"],
        summary_rows
    )

    print("=" * 85)
