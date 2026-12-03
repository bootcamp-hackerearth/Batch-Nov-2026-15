
from abc import ABC, abstractmethod


class Shape(ABC):
    """Base class for all geometric shapes."""

    @abstractmethod
    def area(self):
        """Calculate the area of a shape."""
        pass
