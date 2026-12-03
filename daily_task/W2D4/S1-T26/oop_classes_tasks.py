"""
Classes & Objects Tasks (single file)
1. Define a Book class and create instances
2. Class attribute counting books, @classmethod constructor from a string,
   and a @staticmethod year validator
3. BankAccount with deposit, withdraw and history; error on insufficient funds
4. Assert-based checks
"""
from datetime import datetime


# ---------- Task 1 & 2: Book class ----------
class Book:
    total_books = 0                          # class attribute (shared counter)

    def __init__(self, title, author, year):
        if not Book.is_valid_year(year):
            raise ValueError(f"Invalid year: {year}")
        self.title = title
        self.author = author
        self.year = year
        Book.total_books += 1

    @classmethod
    def from_string(cls, text):
        """Create a Book from 'title,author,year'."""
        parts = [p.strip() for p in text.split(",")]
        if len(parts) != 3:
            raise ValueError("Format must be 'title,author,year'")
        title, author, year = parts
        return cls(title, author, int(year))

    @staticmethod
    def is_valid_year(year):
        return isinstance(year, int) and 0 < year <= datetime.now().year

    def __str__(self):
        return f"'{self.title}' by {self.author} ({self.year})"

    def __repr__(self):
        return f"Book({self.title!r}, {self.author!r}, {self.year})"


# ---------- Task 3: BankAccount ----------
class InsufficientFundsError(Exception):
    """Raised when a withdrawal is more than the balance."""


class BankAccount:
    def __init__(self, owner, balance=0):
        if balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self.owner = owner
        self._balance = balance
        self.history = []
        if balance:
            self.history.append(("opening", balance, self._balance))

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount
        self.history.append(("deposit", amount, self._balance))

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            raise InsufficientFundsError(
                f"Cannot withdraw {amount}; balance is {self._balance}"
            )
        self._balance -= amount
        self.history.append(("withdraw", amount, self._balance))

    def show_history(self):
        print(f"History for {self.owner}:")
        for kind, amount, balance in self.history:
            print(f"  {kind:<10} {amount:>8}  -> balance {balance}")

    def __str__(self):
        return f"{self.owner}'s account: balance {self._balance}"


# ---------- Task 4: Assert-based checks ----------
def run_checks():
    # Book basics
    Book.total_books = 0
    b1 = Book("Python Basics", "Ravi", 2020)
    b2 = Book("Learn OOP", "Anu", 2018)
    assert b1.title == "Python Basics"
    assert b2.author == "Anu"
    assert Book.total_books == 2

    # classmethod constructor
    b3 = Book.from_string("Clean Code, Robert Martin, 2008")
    assert b3.title == "Clean Code"
    assert b3.author == "Robert Martin"
    assert b3.year == 2008
    assert Book.total_books == 3

    # staticmethod validator
    assert Book.is_valid_year(2000) is True
    assert Book.is_valid_year(-5) is False
    assert Book.is_valid_year(3000) is False
    assert Book.is_valid_year("2000") is False

    # invalid year raises and does not increase the count
    try:
        Book("Future Book", "Nobody", 3000)
        assert False, "Expected ValueError"
    except ValueError:
        pass
    assert Book.total_books == 3

    # bad string format raises
    try:
        Book.from_string("only,two")
        assert False, "Expected ValueError"
    except ValueError:
        pass

    # BankAccount
    acc = BankAccount("Ravi", 1000)
    acc.deposit(500)
    acc.withdraw(300)
    assert acc.balance == 1200
    assert len(acc.history) == 3
    assert acc.history[-1] == ("withdraw", 300, 1200)

    # insufficient funds
    try:
        acc.withdraw(5000)
        assert False, "Expected InsufficientFundsError"
    except InsufficientFundsError:
        pass
    assert acc.balance == 1200               # balance unchanged after failure

    # invalid amounts
    for bad in (0, -50):
        try:
            acc.deposit(bad)
            assert False, "Expected ValueError"
        except ValueError:
            pass

    print("All assert checks passed!")


def demo():
    print("--- Books ---")
    b1 = Book("Python Basics", "Ravi", 2020)
    b2 = Book.from_string("Learn OOP, Anu, 2018")
    print(b1)
    print(b2)
    print("Total books created:", Book.total_books)

    print("\n--- Bank Account ---")
    acc = BankAccount("Ravi", 1000)
    acc.deposit(500)
    acc.withdraw(200)
    try:
        acc.withdraw(10000)
    except InsufficientFundsError as e:
        print("Error:", e)
    print(acc)
    acc.show_history()


if __name__ == "__main__":
    demo()
    print("\n--- Running checks ---")
    run_checks()
