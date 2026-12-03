class InsufficientFundsError(Exception):
    pass

class InvalidAmountError(Exception):
    pass


balance = 1000
amount = float(input("Enter amount: "))

try:
    if amount <= 0:
        raise InvalidAmountError("Amount must be positive")

    if amount > balance:
        raise InsufficientFundsError("Insufficient balance")

    balance -= amount
    print("Withdrawal successful")

except (InvalidAmountError, InsufficientFundsError) as e:
    print(e)