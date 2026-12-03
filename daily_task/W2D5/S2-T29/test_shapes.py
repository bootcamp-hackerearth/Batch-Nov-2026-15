
from shapes import Circle, Rectangle, Triangle, Shape

shapes = [
    Circle(5),
    Rectangle(10, 4),
    Triangle(6, 8),
]

for shape in shapes:
    print(f"{type(shape).__name__} area: {shape.area():.2f}")

try:
    Shape()
except TypeError:
    print("Abstract Shape cannot be instantiated directly")
