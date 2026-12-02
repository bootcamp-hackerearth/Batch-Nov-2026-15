
raw_materials = [
    {"lot_id": "LOT101", "material": "Copper", "quantity": 100},
    {"lot_id": "LOT102", "material": "Steel", "quantity": 50},
    {"lot_id": "LOT103", "material": "Aluminium", "quantity": 75},
    {"lot_id": "LOT104", "material": "Copper", "quantity": 120},
    {"lot_id": "LOT105", "material": "Steel", "quantity": 30}
]

production_orders = [
    {"order_id": "PO101", "status": "Completed"},
    {"order_id": "PO102", "status": "Pending"},
    {"order_id": "PO103", "status": "Completed"},
    {"order_id": "PO104", "status": "In Progress"}
]

quality_records = [
    {"serial": "FP101", "result": "Pass"},
    {"serial": "FP102", "result": "Fail"},
    {"serial": "FP103", "result": "Pass"},
    {"serial": "FP104", "result": "Pass"}
]

#list comprehension
lot_ids = [lot["lot_id"] for lot in raw_materials]

print("1. Lot IDs:", lot_ids)

large_lots = [
    lot["lot_id"]
    for lot in raw_materials
    if lot["quantity"] > 50
]

print("2. Large Lots:", large_lots)


materials = [
    lot["material"].upper()
    for lot in raw_materials
]

print("3. Material Names:", materials)

# Dict comprehension
lot_quantities = {
    lot["lot_id"]: lot["quantity"]
    for lot in raw_materials
}

print("4. Lot Quantities:", lot_quantities)

completed_orders = {
    order["order_id"]: order["status"]
    for order in production_orders
    if order["status"] == "Completed"
}

print("5. Completed Orders:", completed_orders)

# set comprehension
unique_materials = {
    lot["material"]
    for lot in raw_materials
}

print("6. Unique Materials:", unique_materials)


