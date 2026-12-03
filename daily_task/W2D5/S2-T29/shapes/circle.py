
import math

from shapes.base import Shape


class Circle(Shape):
    """Represent a circle."""

    def __init__(self, radius):
        if radius <= 0:
            raise ValueError("Radius must be positive")

        self.radius = radius

    def area(self):
        return math.pi * self.radius ** 2
