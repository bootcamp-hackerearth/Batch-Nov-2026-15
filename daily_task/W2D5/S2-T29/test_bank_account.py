
from bank_account import BankAccount

account = BankAccount("Faiz", 1000)

print("Account holder:", account.account_holder)
print("Initial balance:", account.balance)

account.deposit(500)
print("After deposit:", account.balance)

account.withdraw(200)
print("After withdrawal:", account.balance)

# Attempt to modify the read-only property.
try:
    account.balance = 5000
except AttributeError:
    print("Direct balance modification is not allowed")
