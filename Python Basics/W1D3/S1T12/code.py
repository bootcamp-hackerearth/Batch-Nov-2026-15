
# Lot Class
class Lot:
    def __init__(self, lot_id, item_id, lot_number, quantity, unit,
                 status, supplier_id, supplier_lot_no, received_at):

        self.lot_id = lot_id
        self.item_id = item_id
        self.lot_number = lot_number
        self.quantity = quantity
        self.unit = unit
        self.status = status
        self.supplier_id = supplier_id
        self.supplier_lot_no = supplier_lot_no
        self.received_at = received_at


# Production Order Class
class ProductionOrder:
    def __init__(self, po_id, item_id, qty_planned, qty_good,
                 started_at, finished_at):

        self.po_id = po_id
        self.item_id = item_id
        self.qty_planned = qty_planned
        self.qty_good = qty_good
        self.started_at = started_at
        self.finished_at = finished_at


# Creating Objects
lot1 = Lot(1, 101, "LOT001", 500, "kg",
           "Available", 201, "SUP001", "2026-12-02")

order1 = ProductionOrder(1001, 101, 500, 480,
                         "2026-12-02 09:00",
                         "2026-12-02 17:00")


# Displaying Data
print("Lot Number:", lot1.lot_number)
print("Production Order ID:", order1.po_id)
