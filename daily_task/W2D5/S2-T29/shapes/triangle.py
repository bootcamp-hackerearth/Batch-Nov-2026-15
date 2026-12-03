
from shapes.base import Shape


class Triangle(Shape):
    """Represent a triangle."""

    def __init__(self, base, height):
        if base <= 0 or height <= 0:
            raise ValueError("Dimensions must be positive")

        self.base = base
        self.height = height

    def area(self):
        return 0.5 * self.base * self.height
