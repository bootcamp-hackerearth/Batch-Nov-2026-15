# Class, __init__, self, __str__, and @staticmethod
class Box:
    def __init__(self, label, weight):
        self.label = label
        self.weight = weight

    def __str__(self):
        return f"Box({self.label}, {self.weight} kg)"

    @staticmethod
    def is_heavy(weight):
        return weight > 20

b1 = Box("BOX-01", 25)
print(b1)
print("Heavy?", Box.is_heavy(b1.weight))