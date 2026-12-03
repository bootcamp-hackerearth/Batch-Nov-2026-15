"""W3D2 - S1-T35: Money value object with __repr__, __str__, __eq__, __lt__ and sorting."""

from functools import total_ordering


@total_ordering
class Money:
    """Immutable value object representing a monetary amount in a currency."""

    def __init__(self, amount: float | int, currency: str = "INR") -> None:
        if not currency or not currency.strip():
            raise ValueError("Currency code cannot be empty")
        self.amount = round(float(amount), 2)
        self.currency = currency.strip().upper()

    def __repr__(self) -> str:
        return f"Money(amount={self.amount!r}, currency={self.currency!r})"

    def __str__(self) -> str:
        return f"{self.currency} {self.amount:,.2f}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (self.currency, self.amount) == (other.currency, other.amount)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f"Cannot compare {self.currency} with {other.currency}")
        return self.amount < other.amount


if __name__ == "__main__":
    prices = [Money(1499.5, "inr"), Money(299, "INR"), Money(850.75, "INR")]
    print("Repr:", repr(prices[0]))
    print("Str :", str(prices[0]))
    print("Equal check:", Money(299, "INR") == Money(299.0, "inr"))
    print("Sorted prices:", [str(p) for p in sorted(prices)])