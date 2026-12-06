# Encapsulation: protect __qty from invalid negative updates
class StockItem:
    def __init__(self, name, qty):
        self.name = name
        self.__qty = qty              # private attribute

    @property
    def qty(self):
        return self.__qty

    @qty.setter
    def qty(self, value):
        if value < 0:
            raise ValueError("Quantity cannot be negative")
        self.__qty = value

item = StockItem("Steel", 50)
item.qty = 35
print(f"{item.name} qty:", item.qty)