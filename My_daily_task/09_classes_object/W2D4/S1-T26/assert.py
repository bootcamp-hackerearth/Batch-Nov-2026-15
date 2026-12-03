from bank import BankAccount
from book import Book


# Book checks
book1 = Book("Python Basics", 2024)
book2 = Book.from_string("Java Basics,2023")

assert book1.title == "Python Basics"
assert Book.validate_year(2024) is True
assert Book.book_count == 2


# Bank account checks
account = BankAccount(1000)

account.deposit(500)
assert account.balance == 1500

account.withdraw(200)
assert account.balance == 1300


# Insufficient funds check
try:
    account.withdraw(2000)
except ValueError:
    print("Insufficient funds handled correctly")

assert account.balance == 1300

print("All tests passed!")