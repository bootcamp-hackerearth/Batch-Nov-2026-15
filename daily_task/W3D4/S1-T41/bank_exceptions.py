"""W3D4 - S1-T41 (Part 2): Custom exceptions InsufficientFundsError and InvalidAmountError."""


class AccountError(Exception):
    """Base exception for bank account operations."""


class InvalidAmountError(AccountError):
    """Raised when a transaction amount is zero, negative, or non-numeric."""


class InsufficientFundsError(AccountError):
    """Raised when a withdrawal exceeds the available balance."""


class BankAccount:
    """Typed bank account enforcing positive amounts and sufficient funds."""

    def __init__(self, account_holder: str, initial_balance: float = 0.0) -> None:
        if not account_holder or not account_holder.strip():
            raise ValueError("Account holder name cannot be empty")
        if initial_balance < 0:
            raise InvalidAmountError("Initial balance cannot be negative")
        self.account_holder: str = account_holder.strip()
        self.balance: float = round(initial_balance, 2)

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise InvalidAmountError(f"Deposit amount must be positive, got {amount}")
        self.balance = round(self.balance + amount, 2)
        return self.balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise InvalidAmountError(f"Withdrawal amount must be positive, got {amount}")
        if amount > self.balance:
            raise InsufficientFundsError(
                f"Cannot withdraw {amount:.2f}; available balance is {self.balance:.2f}"
            )
        self.balance = round(self.balance - amount, 2)
        return self.balance


if __name__ == "__main__":
    acc = BankAccount("Faiz", 1000.0)
    print("After deposit 500:", acc.deposit(500.0))
    print("After withdraw 300:", acc.withdraw(300.0))

    for bad_call in (lambda: acc.deposit(-50.0), lambda: acc.withdraw(5000.0)):
        try:
            bad_call()
        except AccountError as err:
            print(f"[{type(err).__name__}] {err}")