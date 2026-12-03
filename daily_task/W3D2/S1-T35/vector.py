"""W3D2 - S1-T35: 2D Vector supporting +, -, and scalar *."""


class Vector:
    """2D mathematical vector supporting addition, subtraction, and scalar multiplication."""

    def __init__(self, x: float | int, y: float | int) -> None:
        self.x = float(x)
        self.y = float(y)

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __add__(self, other: object) -> "Vector":
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other: object) -> "Vector":
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: object) -> "Vector":
        if not isinstance(scalar, (int, float)) or isinstance(scalar, bool):
            return NotImplemented
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: object) -> "Vector":
        return self.__mul__(scalar)


if __name__ == "__main__":
    v1 = Vector(3, 4)
    v2 = Vector(1, 2)
    print("v1 + v2 =", v1 + v2)
    print("v1 - v2 =", v1 - v2)
    print("v1 * 3  =", v1 * 3)
    print("3 * v1  =", 3 * v1)