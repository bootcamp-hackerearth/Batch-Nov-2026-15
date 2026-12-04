
class Lot:
    def __init__(self, lot_id, material, quantity):
        self.lot_id = lot_id
        self.material = material
        self.quantity = quantity
        self.status = "Available"

    def display(self):
        print(self.lot_id, self.material,
              self.quantity, self.status)


class ProductionOrder:
    def __init__(self, order_id, lot_id, quantity):
        self.order_id = order_id
        self.lot_id = lot_id
        self.quantity = quantity


class Serial:
    def __init__(self, serial_no, order_id):
        self.serial_no = serial_no
        self.order_id = order_id


class Shipment:
    def __init__(self, shipment_id, serial_no):
        self.shipment_id = shipment_id
        self.serial_no = serial_no
