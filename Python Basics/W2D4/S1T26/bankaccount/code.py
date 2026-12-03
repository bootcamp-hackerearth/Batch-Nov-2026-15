
class InsufficientFundsError(Exception):
    pass


class BankAccount:

    def __init__(self, account_holder, balance=0):

        if balance < 0:
            raise ValueError("Initial balance cannot be negative")

        self.account_holder = account_holder
        self.__balance = balance

    # Read-only property
    @property
    def balance(self):
        return self.__balance

    # Deposit
    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Deposit must be positive")

        self.__balance += amount
        print(f"Deposited Rs.{amount}")

    # Withdraw
    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Withdrawal must be positive")

        if amount > self.__balance:
            raise InsufficientFundsError("Insufficient balance")

        self.__balance -= amount
        print(f"Withdrawn Rs.{amount}")


# Testing

account = BankAccount("Amith", 5000)

print("Initial balance:", account.balance)

account.deposit(2000)
account.withdraw(1000)

print("Final balance:", account.balance)

# This will raise AttributeError:
# account.balance = 10000
