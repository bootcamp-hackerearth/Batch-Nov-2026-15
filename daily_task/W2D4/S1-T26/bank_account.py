
"""Bank account implementation using classes and objects."""

class BankAccount:
    """Represent a bank account with transaction history."""

    def __init__(self, account_holder, initial_balance=0):
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")

        self.account_holder = account_holder
        self.balance = initial_balance
        self.history = []

        self.history.append(
            f"Account created with balance: {initial_balance}"
        )

    def deposit(self, amount):
        """Add money to the account."""

        if amount <= 0:
            raise ValueError("Deposit amount must be positive")

        self.balance += amount

        self.history.append(f"Deposited: {amount}")

        print(f"Deposit successful: {amount}")
        print(f"Current balance: {self.balance}")

    def withdraw(self, amount):
        """Withdraw money if sufficient funds are available."""

        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount

        self.history.append(f"Withdrawn: {amount}")

        print(f"Withdrawal successful: {amount}")
        print(f"Current balance: {self.balance}")

    def display_history(self):
        """Display all account transactions."""

        print(f"\nTransaction History: {self.account_holder}")
        print("-" * 40)

        for transaction in self.history:
            print(transaction)

        print("-" * 40)
        print(f"Available balance: {self.balance}")


# Create a bank account.
account1 = BankAccount("Faiz", 5000)

print("Account Holder:", account1.account_holder)
print("Initial Balance:", account1.balance)

# Perform transactions.
print("\n--- Deposit ---")
account1.deposit(2000)

print("\n--- Withdrawal ---")
account1.withdraw(1500)

# Display transaction history.
account1.display_history()

# Demonstrate insufficient funds.
print("\n--- Insufficient Funds Test ---")

try:
    account1.withdraw(10000)
except ValueError as error:
    print("Transaction failed:", error)

# Display final balance.
print("\nFinal Balance:", account1.balance)
