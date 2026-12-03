
from shapes.base import Shape


class Rectangle(Shape):
    """Represent a rectangle."""

    def __init__(self, length, width):
        if length <= 0 or width <= 0:
            raise ValueError("Dimensions must be positive")

        self.length = length
        self.width = width

    def area(self):
        return self.length * self.width
