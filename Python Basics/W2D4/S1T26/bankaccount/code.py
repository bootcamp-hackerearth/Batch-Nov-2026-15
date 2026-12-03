
# Custom exception

class InsufficientFundsError(Exception):
    pass


class BankAccount:

    def __init__(self, account_holder, balance=0):

        if balance < 0:
            raise ValueError("Initial balance cannot be negative")

        self.account_holder = account_holder
        self.balance = balance
        self.history = []

        self.history.append(
            f"Account opened with Rs.{balance}"
        )

    # Deposit method
    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Deposit amount must be positive")

        self.balance += amount

        self.history.append(
            f"Deposited: Rs.{amount}"
        )

        print(f"Rs.{amount} deposited successfully")

    # Withdraw method
    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise InsufficientFundsError(
                "Insufficient account balance"
            )

        self.balance -= amount

        self.history.append(
            f"Withdrawn: Rs.{amount}"
        )

        print(f"Rs.{amount} withdrawn successfully")

    # Display balance
    def display_balance(self):

        print(f"Account Holder: {self.account_holder}")
        print(f"Current Balance: Rs.{self.balance}")

    # Transaction history
    def get_history(self):

        print("\nTransaction History:")

        for transaction in self.history:
            print(transaction)


# Creating account

account1 = BankAccount("Amith", 5000)

# Performing transactions

account1.deposit(2000)

account1.withdraw(1500)

account1.display_balance()

account1.get_history()

# Testing insufficient funds

try:
    account1.withdraw(10000)

except InsufficientFundsError as e:
    print("Transaction failed:", e)
