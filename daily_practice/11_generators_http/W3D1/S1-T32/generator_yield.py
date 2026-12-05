# Generator function (yield) and generator expression
def stream_ready_lots(lots):
    for lot in lots:
        if lot["status"] == "available":
            yield lot["lot_id"]

factory_lots = [
    {"lot_id": "LOT-001", "status": "available", "qty": 100},
    {"lot_id": "LOT-002", "status": "hold", "qty": 50},
    {"lot_id": "LOT-003", "status": "available", "qty": 80},
]

# Generator function yields one ID at a time
for ready_id in stream_ready_lots(factory_lots):
    print("Ready lot:", ready_id)

# Generator expression for lazy total quantity
ready_qty = sum(lot["qty"] for lot in factory_lots if lot["status"] == "available")
print("Total ready qty:", ready_qty)